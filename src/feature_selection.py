"""So sánh xếp hạng đặc trưng và mất cân bằng trong Group CV."""

from time import perf_counter

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.feature_selection import f_classif, mutual_info_classif
from sklearn.metrics import classification_report, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.preprocessing import OrdinalEncoder

from .tabular import (
    CATEGORICAL, FEATURES, NUMERIC, SEED,
    categorical_matrices, group_splits, logistic, numeric_matrices, pooled_categories,
)


def matrix_pair(train, other, y):
    number_a, number_b = numeric_matrices(train, other)
    cat_a, cat_b, blocks = categorical_matrices(train, other, y, "One-Hot")
    return (
        pd.concat([number_a, cat_a], axis=1),
        pd.concat([number_b, cat_b], axis=1),
        {**{c: [c] for c in NUMERIC}, **blocks},
    )


def block_columns(blocks, features):
    return [col for c in FEATURES if c in features for col in blocks[c]]


def feature_rankings(raw, z, y, blocks):
    """Xếp hạng ở mức thuộc tính gốc, giữ toàn bộ dummy của thuộc tính đã chọn."""
    f, p = f_classif(z[NUMERIC], y)
    anova = pd.DataFrame({"feature": NUMERIC, "score": f, "p_reference": p})
    cats, _ = pooled_categories(raw, raw)
    chi_rows = []
    for col in CATEGORICAL:
        table = pd.crosstab(cats[col], y)
        chi, p, df, expected = stats.chi2_contingency(table)
        chi_rows.append({
            "feature": col, "score": np.sqrt(chi / (table.to_numpy().sum() * (min(table.shape) - 1))),
            "chi2": chi, "p_reference": p, "df": df, "expected_lt_5_pct": 100 * np.mean(expected < 5),
        })
    chi_square = pd.DataFrame(chi_rows)
    cat_codes = OrdinalEncoder().fit_transform(cats)
    matrix = np.column_stack([z[NUMERIC], cat_codes])
    mi = mutual_info_classif(
        matrix, y, discrete_features=[False] * len(NUMERIC) + [True] * len(CATEGORICAL),
        n_neighbors=3, random_state=SEED, n_jobs=1,
    )
    tables = {
        "ANOVA": anova, "Chi-square": chi_square,
        "Mutual Information": pd.DataFrame({"feature": FEATURES, "score": mi}),
    }
    models = {
        "Random Forest": RandomForestClassifier(
            n_estimators=100, max_depth=12, min_samples_leaf=3, random_state=SEED, n_jobs=2,
        ),
        "Gradient Boosting": GradientBoostingClassifier(
            n_estimators=25, max_depth=2, learning_rate=.1, subsample=.8, random_state=SEED,
        ),
    }
    for name, model in models.items():
        model.fit(z.to_numpy(dtype=np.float32), y)
        scores = pd.Series(model.feature_importances_, index=z.columns)
        tables[name] = pd.DataFrame({
            "feature": FEATURES, "score": [scores.loc[blocks[c]].sum() for c in FEATURES],
        })

    # RFE theo block. Mỗi vòng fit lại LR trước khi loại block điểm thấp nhất.
    remaining = list(FEATURES)
    removed = []
    while len(remaining) > 1:
        cols = block_columns(blocks, remaining)
        coef = pd.Series(np.square(logistic().fit(z[cols], y).coef_).mean(axis=0), index=cols)
        weakest = min(remaining, key=lambda c: coef.loc[blocks[c]].mean())
        remaining.remove(weakest)
        removed.append(weakest)
    order = remaining + removed[::-1]
    tables["RFE"] = pd.DataFrame({"feature": order, "score": range(len(order), 0, -1)})
    return {
        name: table.sort_values(["score", "feature"], ascending=[False, True]).reset_index(drop=True)
        for name, table in tables.items()
    }


def f1_macro(y, prediction):
    return f1_score(y, prediction, average="macro", zero_division=0)


def feature_cv(x, y, groups):
    rows, rankings = [], []
    for fold, (fit, valid) in enumerate(group_splits(y, groups), start=1):
        raw, validation = x.iloc[fit], x.iloc[valid]
        ya, yb = y.iloc[fit], y.iloc[valid]
        za, zb, blocks = matrix_pair(raw, validation, ya)
        d = DummyClassifier(strategy="most_frequent").fit(za, ya)
        rows.append({"fold": fold, "method": "Dummy", "k": 0, "dims": 0, "f1_macro": f1_macro(yb, d.predict(zb))})
        tables = feature_rankings(raw, za, ya, blocks)
        tables["LR toàn bộ"] = pd.DataFrame({"feature": FEATURES})
        for method, table in tables.items():
            rank = table["feature"].tolist()
            if method != "LR toàn bộ":
                rankings.append(table.assign(fold=fold, method=method, rank=np.arange(len(rank)) + 1))
            counts = [len(rank)]
            if method != "LR toàn bộ":
                counts = sorted({len(rank), *[k for k in (3, 6, 9) if k < len(rank)]})
            for k in counts:
                cols = block_columns(blocks, rank[:k])
                start = perf_counter()
                pred = logistic().fit(za[cols], ya).predict(zb[cols])
                rows.append({
                    "fold": fold, "method": method, "k": k, "dims": len(cols),
                    "f1_macro": f1_macro(yb, pred), "seconds_lr": perf_counter() - start,
                })
    return pd.DataFrame(rows), pd.concat(rankings, ignore_index=True)


def classification_metrics(y, model, x):
    pred = model.predict(x)
    proba = model.predict_proba(x)
    return {
        "precision_macro": precision_score(y, pred, average="macro", zero_division=0),
        "recall_macro": recall_score(y, pred, average="macro", zero_division=0),
        "f1_macro": f1_macro(y, pred),
        "roc_auc_macro_ovr": roc_auc_score(y, proba, labels=model.classes_, multi_class="ovr", average="macro"),
    }


def resampling_scores(train, other, ya, yb, report_classes=False):
    from imblearn.over_sampling import ADASYN, SMOTE
    from imblearn.under_sampling import RandomUnderSampler

    za, zb, _ = matrix_pair(train, other, ya)
    methods = {
        "Gốc": None,
        "SMOTE": SMOTE(k_neighbors=5, random_state=SEED),
        "ADASYN": ADASYN(n_neighbors=5, random_state=SEED),
        "Random Under-sampling": RandomUnderSampler(random_state=SEED),
    }
    rows, counts, by_class = [], [], []
    for name, sampler in methods.items():
        start = perf_counter()
        data, target = (za, ya) if sampler is None else sampler.fit_resample(za, ya)
        model = logistic().fit(data, target)
        rows.append({
            "method": name, "n_fit": len(target), "n_eval": len(yb),
            **classification_metrics(yb, model, zb), "seconds": perf_counter() - start,
        })
        counts.append(pd.Series(target).value_counts().rename(name))
        if report_classes:
            report = classification_report(
                yb, model.predict(zb), labels=model.classes_, output_dict=True, zero_division=0,
            )
            per_genre = pd.DataFrame.from_dict({label: report[label] for label in model.classes_}, orient="index")
            by_class.append(per_genre.rename_axis("Genre").reset_index().assign(method=name))
    return (
        pd.DataFrame(rows), pd.concat(counts, axis=1).sort_index(),
        pd.concat(by_class, ignore_index=True) if report_classes else None,
    )
