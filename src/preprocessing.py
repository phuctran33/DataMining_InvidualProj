"""Thí nghiệm tiền xử lý chỉ dùng dữ liệu development hoặc train fold."""

from time import perf_counter
import warnings

import numpy as np
import pandas as pd
from scipy import stats
from sklearn import config_context
from sklearn.cluster import DBSCAN
from sklearn.ensemble import IsolationForest
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer, KNNImputer, SimpleImputer
from sklearn.metrics import f1_score
from sklearn.neighbors import LocalOutlierFactor, NearestNeighbors
from sklearn.preprocessing import MinMaxScaler, QuantileTransformer, RobustScaler, StandardScaler

from .tabular import (
    CATEGORICAL, ENCODERS, NUMERIC, SEED,
    categorical_matrices, group_splits, logistic, numeric_matrices,
)


def mask_observed(frame, seed):
    """Che ngẫu nhiên đúng khoảng 10% giá trị có thật trong mỗi cột."""
    rng = np.random.default_rng(seed)
    mask = np.zeros(frame.shape, dtype=bool)
    for j, col in enumerate(frame):
        observed = np.flatnonzero(frame[col].notna())
        mask[rng.choice(observed, round(0.1 * len(observed)), replace=False), j] = True
    return pd.DataFrame(mask, index=frame.index, columns=frame.columns)


def compare_imputation(x, repeats=3, chains=5):
    """So sánh cùng mask và cùng miền giá trị hợp lệ trên nhiều lần che."""
    truth = x[NUMERIC]
    lower = np.array([-np.inf if col == "Year_of_Release" else 0 for col in NUMERIC])
    upper = np.array([{"Critic_Score": 100, "User_Score": 10}.get(col, np.inf) for col in NUMERIC])
    numeric_rows, cat_rows, mask_rows = [], [], []
    for repeat in range(repeats):
        seed = SEED + repeat
        mask = mask_observed(truth, seed)
        hidden = truth.mask(mask)
        scaler = StandardScaler().fit(hidden)
        z = scaler.transform(hidden)
        assert (scaler.scale_ > 0).all() and (hidden.std(ddof=0) > 0).all()
        for col in NUMERIC:
            mask_rows.extend((seed, i, col) for i in mask.index[mask[col]])

        predictions = {}
        for strategy in ("mean", "median", "most_frequent"):
            start = perf_counter()
            pred = SimpleImputer(strategy=strategy).fit_transform(hidden)
            predictions[strategy] = (pred, perf_counter() - start, None)
        for k in (3, 5, 10):
            start = perf_counter()
            with config_context(working_memory=128):
                pred = scaler.inverse_transform(KNNImputer(n_neighbors=k).fit_transform(z))
            predictions[f"kNN ({k})"] = (pred, perf_counter() - start, None)

        start = perf_counter()
        draws = []
        for chain in range(chains):
            fit = IterativeImputer(
                sample_posterior=True, max_iter=10, random_state=seed * 100 + chain,
                min_value=(lower - scaler.mean_) / scaler.scale_,
                max_value=(upper - scaler.mean_) / scaler.scale_,
            )
            draws.append(scaler.inverse_transform(fit.fit_transform(z)))
        draws = np.clip(np.stack(draws), lower, upper)
        predictions["MICE (trung bình chuỗi)"] = (
            draws.mean(axis=0), perf_counter() - start, draws.std(axis=0, ddof=1),
        )
        for method, (pred, seconds, spread) in predictions.items():
            pred = np.clip(pred, lower, upper)
            for j, col in enumerate(NUMERIC):
                m = mask[col].to_numpy()
                residual = pred[m, j] - truth[col].to_numpy()[m]
                rmse = np.sqrt(np.mean(residual ** 2))
                numeric_rows.append({
                    "seed": seed, "method": method, "feature": col, "n_masked": int(m.sum()),
                    "rmse": rmse, "nrmse": rmse / scaler.scale_[j],
                    "mean_draw_sd": spread[m, j].mean() if spread is not None else np.nan,
                    "seconds_per_run": seconds,
                })

        # RMSE không có nghĩa với chuỗi. Dùng accuracy cho mode phân loại.
        cat = x[CATEGORICAL]
        cat_mask = mask_observed(cat, seed + 1000)
        masked_cat = cat.mask(cat_mask)
        for col in CATEGORICAL:
            mode = masked_cat[col].mode().iat[0]
            hold = cat_mask[col]
            cat_rows.append({
                "seed": seed + 1000, "feature": col, "mode": mode, "n_masked": int(hold.sum()),
                "accuracy": cat.loc[hold, col].eq(mode).mean(),
            })
            mask_rows.extend((seed + 1000, i, col) for i in cat_mask.index[hold])
    return (
        pd.DataFrame(numeric_rows), pd.DataFrame(cat_rows),
        pd.DataFrame(mask_rows, columns=["seed", "csv_row_index", "feature"]),
    )


def compare_outliers(x):
    numeric = x[NUMERIC]
    q1, q3 = numeric.quantile(.25), numeric.quantile(.75)
    mean, sd = numeric.mean(), numeric.std(ddof=0)
    bounds = pd.DataFrame({
        "IQR_low": q1 - 1.5 * (q3 - q1), "IQR_high": q3 + 1.5 * (q3 - q1),
        "Z_low": mean - 3 * sd, "Z_high": mean + 3 * sd,
    })
    iqr_flags = numeric.lt(bounds["IQR_low"]) | numeric.gt(bounds["IQR_high"])
    z_flags = numeric.lt(bounds["Z_low"]) | numeric.gt(bounds["Z_high"])
    bounds["IQR_n"] = iqr_flags.sum()
    bounds["Z_n"] = z_flags.sum()
    flags = pd.DataFrame({"IQR": iqr_flags.any(axis=1), "Z-score": z_flags.any(axis=1)})

    complete = numeric.fillna(numeric.median())
    skewed = [c for c in NUMERIC if c.endswith(("_Sales", "_Count"))]
    complete[skewed] = np.log1p(complete[skewed])
    space = RobustScaler().fit_transform(complete)
    for c in (.01, .05, .10):
        flags[f"IF ({c:g})"] = IsolationForest(
            n_estimators=100, contamination=c, random_state=SEED, n_jobs=2,
        ).fit_predict(space) == -1
    unique_space, reverse = np.unique(space, axis=0, return_inverse=True)
    lof_diagnostics = []
    for k in (10, 20, 50):
        with warnings.catch_warnings(record=True) as caught:
            warnings.filterwarnings("always", message="Duplicate values are leading.*", category=UserWarning)
            original = LocalOutlierFactor(n_neighbors=k).fit_predict(space) == -1
        flags[f"LOF ({k})"] = original
        # Khảo sát độ nhạy khi mỗi tọa độ chỉ xuất hiện một lần.
        unique_flags = LocalOutlierFactor(n_neighbors=k).fit_predict(unique_space) == -1
        expanded = unique_flags[reverse]
        union = (original | expanded).sum()
        duplicate_warning = any(str(w.message).startswith("Duplicate values are leading") for w in caught)
        for warning in caught:
            if not str(warning.message).startswith("Duplicate values are leading"):
                warnings.warn_explicit(warning.message, warning.category, warning.filename, warning.lineno)
        lof_diagnostics.append({
            "neighbors": k, "extra_duplicate_rows": len(space) - len(unique_space),
            "duplicate_warning": duplicate_warning, "n_original": original.sum(),
            "n_unique_then_expand": expanded.sum(),
            "jaccard": (original & expanded).sum() / union if union else 1.0,
        })
    min_samples = 10
    neighbors = NearestNeighbors(n_neighbors=min_samples).fit(space)
    kth = neighbors.kneighbors(space)[0][:, -1]
    eps = float(np.quantile(kth, .95))
    clusters = DBSCAN(eps=eps, min_samples=min_samples).fit_predict(space)
    flags["DBSCAN"] = clusters == -1
    dbscan = pd.Series({
        "min_samples": min_samples, "eps_q95": eps,
        "n_clusters": len(set(clusters) - {-1}), "n_noise": flags["DBSCAN"].sum(),
    })
    return flags, bounds, dbscan, kth, pd.DataFrame(lof_diagnostics)


def outlier_effects(x, flags):
    names = flags.columns
    overlap = pd.DataFrame(index=names, columns=names, dtype=float)
    for a in names:
        for b in names:
            union = (flags[a] | flags[b]).sum()
            overlap.loc[a, b] = (flags[a] & flags[b]).sum() / union if union else 1.0
    results = []
    for method in names:
        for feature in NUMERIC:
            before = x[feature].dropna()
            after = x.loc[~flags[method], feature].dropna()
            result = stats.ks_2samp(before, after, method="asymp")
            results.append({
                "method": method, "feature": feature, "n_before": len(before),
                "n_after": len(after), "KS_D": result.statistic, "p_reference": result.pvalue,
                "median_before": before.median(), "median_after": after.median(),
            })
    return overlap, pd.DataFrame(results)


def make_scalers(n_rows):
    return {
        "Min-Max": MinMaxScaler(),
        "Z-score": StandardScaler(),
        "Robust": RobustScaler(),
        "Quantile uniform": QuantileTransformer(
            n_quantiles=min(1000, n_rows), output_distribution="uniform",
            subsample=None, random_state=SEED,
        ),
    }


def compare_scaling(x, y, groups):
    numeric = x[NUMERIC].fillna(x[NUMERIC].median())
    views = {"Trước scale": numeric}
    for name, scaler in make_scalers(len(x)).items():
        views[name] = pd.DataFrame(scaler.fit_transform(numeric), index=x.index, columns=NUMERIC)
    # Chọn một dòng ngẫu nhiên theo seed cho mỗi tên game để giảm lặp theo nhóm.
    unique_rows = groups.sample(frac=1, random_state=SEED).drop_duplicates().index
    group_rows = [y.loc[unique_rows][lambda s: s == label].index for label in sorted(y.unique())]
    summary = []
    for name, frame in views.items():
        for col in NUMERIC:
            values = frame[col]
            result = stats.levene(*(values.loc[idx] for idx in group_rows), center="median")
            summary.append({
                "method": name, "feature": col, "min": values.min(), "max": values.max(),
                "median": values.median(), "std": values.std(ddof=0),
                "iqr": values.quantile(.75) - values.quantile(.25),
                "n_games_levene": len(unique_rows), "Levene_W": result.statistic,
                "Levene_p": result.pvalue,
            })
    return views, pd.DataFrame(summary)


def scaling_cv(x, y, groups):
    """Giữ nguyên cách chia, điền median, One-Hot và LR. Chỉ đổi scaler số."""
    scores = []
    iteration_limit = 250
    for fold, (fit, valid) in enumerate(group_splits(y, groups), start=1):
        train, validation = x.iloc[fit], x.iloc[valid]
        ya, yb = y.iloc[fit], y.iloc[valid]
        ca, cb, _ = categorical_matrices(train, validation, ya, "One-Hot")
        for method, scaler in make_scalers(len(train)).items():
            na, nb = numeric_matrices(train, validation, scaler=scaler)
            model = logistic(max_iter=iteration_limit, solver="newton-cg")
            model.fit(pd.concat([na, ca], axis=1), ya)
            prediction = model.predict(pd.concat([nb, cb], axis=1))
            scores.append({
                "fold": fold, "method": method, "n_validation": len(yb),
                "f1_macro": f1_score(yb, prediction, average="macro"),
                "iterations": int(model.n_iter_.max()), "hit_limit": bool((model.n_iter_ >= iteration_limit).any()),
            })
    return pd.DataFrame(scores)


def vif_details(matrix):
    """VIF theo ma trận tương quan. Null space nhận diện cột cộng tuyến hoàn hảo."""
    centered = matrix - matrix.mean()
    scale = centered.std(ddof=0)
    active = scale.gt(0)
    z = centered.loc[:, active].to_numpy() / scale[active].to_numpy()
    corr = z.T @ z / len(matrix)
    eigenvalues, vectors = np.linalg.eigh(corr)
    keep = eigenvalues > np.finfo(float).eps * len(corr) * 100
    in_span_of_others = np.square(vectors[:, ~keep]).sum(axis=1) > 1e-10
    diagonal = (np.square(vectors[:, keep]) / eigenvalues[keep]).sum(axis=1)
    values = pd.Series(np.nan, index=matrix.columns)
    values.loc[active] = np.where(in_span_of_others, np.inf, np.maximum(diagonal, 1))
    return values


def encoding_cv(x, y, groups):
    scores = []
    for fold, (fit, valid) in enumerate(group_splits(y, groups), start=1):
        a, b = x.iloc[fit], x.iloc[valid]
        ya, yb = y.iloc[fit], y.iloc[valid]
        na, nb = numeric_matrices(a, b)
        inner = group_splits(ya, groups.iloc[fit], seed=SEED + fold, n_splits=4)
        for method in ENCODERS:
            start = perf_counter()
            ca, cb, _ = categorical_matrices(a, b, ya, method, inner)
            za, zb = pd.concat([na, ca], axis=1), pd.concat([nb, cb], axis=1)
            pred = logistic().fit(za, ya).predict(zb)
            scores.append({
                "fold": fold, "method": method, "f1_macro": f1_score(yb, pred, average="macro"),
                "encoded_dims": za.shape[1], "seconds": perf_counter() - start,
            })
    return pd.DataFrame(scores)


def compare_encodings(x, y, groups):
    scores = encoding_cv(x, y, groups)
    # Xem VIF trên development; bỏ một dummy tham chiếu mỗi block One-Hot
    # để không đếm lại đa cộng tuyến tất định do tổng các dummy bằng 1.
    nx, _ = numeric_matrices(x, x)
    inner = group_splits(y, groups, n_splits=4)
    details = []
    for method in ENCODERS:
        cx, _, blocks = categorical_matrices(x, x, y, method, inner)
        reference = [
            columns[0] for feature, columns in blocks.items()
            if method == "One-Hot" or (method == "Binary" and category_count(x, feature) <= 20)
        ]
        vif = vif_details(pd.concat([nx, cx.drop(columns=reference)], axis=1))
        details.append(pd.DataFrame({"method": method, "column": vif.index, "vif": vif.to_numpy()}))
    return scores, pd.concat(details, ignore_index=True)


def category_count(x, feature):
    # Cùng quy ước với Binary: thiếu được tính như một nhãn.
    return x[feature].nunique(dropna=False)
