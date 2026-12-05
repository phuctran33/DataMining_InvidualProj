"""Thiết kế chia tập và biểu diễn đặc trưng dùng chung cho phần dữ liệu bảng."""

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

from .data import NUMERIC_COLUMNS, load_video_games

SEED = 42
NUMERIC = [c for c in NUMERIC_COLUMNS if c != "Global_Sales"]
CATEGORICAL = ["Platform", "Publisher", "Developer", "Rating"]
FEATURES = NUMERIC + CATEGORICAL
MISSING = "<thiếu>"
RARE = "<hiếm hoặc mới>"
MIN_FREQUENCY = 20
ENCODERS = ["One-Hot", "Ordinal", "Target OOF", "Binary", "Frequency"]


def group_splits(y, groups, seed=SEED, n_splits=5):
    """Chia theo tên, kiểm tra mọi lớp và tính rời nhau của nhóm."""
    splitter = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    splits = list(splitter.split(np.zeros(len(y)), y, groups))
    labels = set(y)
    for fit, valid in splits:
        if set(groups.iloc[fit]) & set(groups.iloc[valid]):
            raise RuntimeError("Hai tập có tên game trùng.")
        if set(y.iloc[fit]) != labels or set(y.iloc[valid]) != labels:
            raise RuntimeError("Một tập thiếu lớp Genre.")
    return splits


def genre_task(frame=None):
    """Trả X, y, nhóm và vị trí development/test theo một quy tắc cố định."""
    df = load_video_games() if frame is None else frame
    labeled = df.loc[df["Genre"].notna()]
    x = labeled[FEATURES].copy()
    y = labeled["Genre"].copy()
    # Chuẩn hóa cách viết tên tối thiểu. Giữ các dòng không tên trong một nhóm.
    groups = labeled["Name"].str.normalize("NFKC").str.strip().str.casefold().fillna(MISSING)
    development, test = group_splits(y, groups)[0]
    return x, y, groups, development, test


def logistic(max_iter=1000, solver="lbfgs"):
    return LogisticRegression(C=1, max_iter=max_iter, solver=solver, random_state=SEED)


def numeric_matrices(train, other, scaler=None):
    imputer = SimpleImputer(strategy="median")
    a = imputer.fit_transform(train[NUMERIC])
    b = imputer.transform(other[NUMERIC])
    if scaler is None:
        scaler = StandardScaler()
    scaler.fit(a)
    return (
        pd.DataFrame(scaler.transform(a), index=train.index, columns=NUMERIC),
        pd.DataFrame(scaler.transform(b), index=other.index, columns=NUMERIC),
    )


def category_values(x):
    return x[CATEGORICAL].fillna(MISSING)


def pooled_categories(train, other):
    """Học nhóm nhãn hiếm từ train. Giữ thiếu như một nhãn riêng."""
    a, b = category_values(train), category_values(other)
    for col in CATEGORICAL:
        counts = a[col].value_counts()
        kept = counts[counts >= MIN_FREQUENCY].index.union([MISSING])
        a[col] = a[col].where(a[col].isin(kept), RARE)
        b[col] = b[col].where(b[col].isin(kept), RARE)
    return a, b


def _target_block(source, labels, target, classes, smoothing=20):
    # P(y=c|nhãn) làm trơn về tỉ lệ lớp của tập fit.
    one_hot = pd.get_dummies(labels).reindex(columns=classes, fill_value=0)
    prior = one_hot.mean()
    counts = one_hot.groupby(source).sum()
    rates = (counts + smoothing * prior).div(counts.sum(axis=1) + smoothing, axis=0)
    return rates.reindex(target.to_numpy()).fillna(prior).to_numpy()[:, :-1]


def categorical_matrices(train, other, y, method, inner_splits=None):
    """Mã hóa một cặp train/validation, với target encoding OOF theo nhóm."""
    raw_a, raw_b = category_values(train), category_values(other)
    pooled_a, pooled_b = pooled_categories(train, other)
    classes = sorted(y.unique())
    train_blocks, other_blocks, blocks = [], [], {}
    for col in CATEGORICAL:
        a, b = raw_a[col], raw_b[col]
        if method == "Target OOF":
            if inner_splits is None:
                raise ValueError("Target Encoding cần các fold nội bộ theo nhóm.")
            u = np.full((len(train), len(classes) - 1), np.nan)
            for fit, valid in inner_splits:
                u[valid] = _target_block(a.iloc[fit], y.iloc[fit], a.iloc[valid], classes)
            if not np.isfinite(u).all():
                raise RuntimeError("Thiếu biểu diễn target OOF cho một số dòng.")
            v = _target_block(a, y, b, classes)
            suffix = classes[:-1]
        elif method == "Frequency":
            freq = a.value_counts(normalize=True)
            u = a.map(freq).fillna(0).to_numpy()[:, None]
            v = b.map(freq).fillna(0).to_numpy()[:, None]
            suffix = ["freq"]
        elif method == "Binary" and a.nunique() > 20:
            lookup = {value: i for i, value in enumerate(sorted(a.unique()), start=1)}
            bits = len(lookup).bit_length()
            u = (a.map(lookup).fillna(0).to_numpy(dtype=int)[:, None] >> np.arange(bits)) & 1
            v = (b.map(lookup).fillna(0).to_numpy(dtype=int)[:, None] >> np.arange(bits)) & 1
            suffix = [f"bit{i}" for i in range(bits)]
        elif method == "Ordinal":
            encoder = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1)
            u = encoder.fit_transform(a.to_frame())
            v = encoder.transform(b.to_frame())
            scaler = StandardScaler().fit(u)
            u, v = scaler.transform(u), scaler.transform(v)
            suffix = ["code"]
        elif method in ("One-Hot", "Binary"):
            encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
            u = encoder.fit_transform(pooled_a[[col]])
            v = encoder.transform(pooled_b[[col]])
            suffix = encoder.categories_[0]
        else:
            raise ValueError(f"Encoder không hỗ trợ: {method}")
        columns = [f"{col}::{value}" for value in suffix]
        blocks[col] = columns
        train_blocks.append(pd.DataFrame(u, index=train.index, columns=columns))
        other_blocks.append(pd.DataFrame(v, index=other.index, columns=columns))
    return pd.concat(train_blocks, axis=1), pd.concat(other_blocks, axis=1), blocks
