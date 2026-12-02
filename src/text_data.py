"""Tải và chia mẫu AG News theo bản phát hành gốc."""

import hashlib
from pathlib import Path
import shutil
from urllib.request import Request, urlopen
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd

from .paths import RAW_DIR
from .text_preprocessing import clean_text

DATASET = "fancyzhx/ag_news"
DATASET_REVISION = "eb185aade064a813bc0b7f42de02595523103ca4"
LABELS = ["World", "Sports", "Business", "Sci/Tech"]
SEED = 42
PER_CLASS = {"train": 3000, "test": 500}
MODEL = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"


def download_file(url, destination):
    """Dùng file cục bộ hoặc tải qua file tạm trước khi đặt tên chính thức."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.is_file():
        # Xet CDN cấp URL đã ký. Query không cho proxy dùng lại URL chuyển hướng cũ.
        from time import time

        request = Request(f"{url}?download=true&ts={int(time())}", headers={"User-Agent": "hcmus-data-mining/1"})
        temp_path = None
        try:
            with urlopen(request, timeout=120) as response:
                with NamedTemporaryFile(dir=destination.parent, delete=False) as temp:
                    temp_path = Path(temp.name)
                    shutil.copyfileobj(response, temp)
            temp_path.replace(destination)
        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)
    return destination


def file_sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _read_split(split):
    name = f"{split}-00000-of-00001.parquet"
    url = f"https://huggingface.co/datasets/{DATASET}/resolve/{DATASET_REVISION}/data/{name}"
    path = download_file(url, RAW_DIR / "ag_news" / DATASET_REVISION / name)
    frame = pd.read_parquet(path, columns=["text", "label"])
    if len(frame) != {"train": 120000, "test": 7600}[split]:
        raise ValueError(f"Số dòng khác metadata đã ghim: {path}")
    if not frame["label"].dropna().isin(range(len(LABELS))).all():
        raise ValueError(f"Nhãn ngoài schema AG News: {path}")
    frame["label"] = frame["label"].map(dict(enumerate(LABELS)))
    frame["original_row"] = np.arange(len(frame))
    clean = frame["text"].fillna("").map(clean_text)
    frame["dedup_key"] = clean.str.replace(r"[.!?]", " ", regex=True).str.split().str.join(" ")
    return frame, path


def load_ag_news():
    """Giữ split chính thức, lọc trùng theo văn bản đã chuẩn hóa rồi lấy mẫu đều lớp."""
    train, train_path = _read_split("train")
    test, test_path = _read_split("test")
    audit, samples = [], []
    train_keys = set(train["dedup_key"]) - {""}
    for split, frame, path in (("train", train, train_path), ("test", test, test_path)):
        valid = frame.loc[frame["label"].notna() & frame["dedup_key"].ne("")]
        conflicts = valid.groupby("dedup_key")["label"].nunique()
        conflict_rows = valid["dedup_key"].isin(conflicts[conflicts > 1].index)
        consistent = valid.loc[~conflict_rows]
        distinct = consistent.drop_duplicates("dedup_key")
        eligible = distinct if split == "train" else distinct.loc[~distinct["dedup_key"].isin(train_keys)]
        sampled = eligible.groupby("label").sample(n=PER_CLASS[split], random_state=SEED)
        sampled = sampled.sample(frac=1, random_state=SEED).reset_index(drop=True)
        samples.append(sampled)
        audit.append({
            "split": split, "source_rows": len(frame), "blank_or_missing_label": len(frame)-len(valid),
            "conflicting_rows_removed": int(conflict_rows.sum()),
            "duplicate_rows_removed": len(consistent)-len(distinct),
            "cross_split_rows_removed": len(distinct)-len(eligible), "eligible": len(eligible),
            "sampled": len(sampled), "sha256": file_sha256(path),
        })
    development, holdout = samples
    assert development["dedup_key"].is_unique and holdout["dedup_key"].is_unique
    assert not set(development["dedup_key"]) & set(holdout["dedup_key"])
    return development, holdout, pd.DataFrame(audit)


def minilm_files():
    """Tải đúng model, tokenizer và cấu hình pooling của revision đã ghim."""
    root = RAW_DIR / "text_models" / MODEL_REVISION
    base = f"https://huggingface.co/{MODEL}/resolve/{MODEL_REVISION}"
    files = (
        "config.json", "model.safetensors", "modules.json", "1_Pooling/config.json",
        "config_sentence_transformers.json", "sentence_bert_config.json",
        "tokenizer.json", "tokenizer_config.json", "special_tokens_map.json", "vocab.txt",
    )
    for remote in files:
        download_file(f"{base}/{remote}", root / remote)
    return root
