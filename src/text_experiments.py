"""Phép đo cho thí nghiệm văn bản. Fit trên train và transform holdout."""

from collections import Counter
from functools import lru_cache
from itertools import combinations
from time import perf_counter
import os
import warnings

import numpy as np
import pandas as pd
from nltk.corpus import wordnet
from nltk.stem import PorterStemmer, SnowballStemmer, WordNetLemmatizer
from nltk.tokenize.punkt import PunktSentenceTokenizer, PunktTrainer
from scipy import sparse
from scipy.special import xlogy
from sklearn.base import clone
from sklearn.feature_extraction.text import CountVectorizer, ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics import accuracy_score, f1_score, silhouette_score
from sklearn.model_selection import StratifiedKFold
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import normalize
from tokenizers import Tokenizer, models, pre_tokenizers, trainers

from .paths import RAW_DIR
from .text_data import SEED, download_file, minilm_files
from .text_preprocessing import words

STOPWORDS = ENGLISH_STOP_WORDS - {"no", "not", "nor", "never"}
WORDNET_REVISION = "550b6625bcef1f2abff2ff770a5a0d272c9c6b2a"


def wordnet_path():
    import nltk

    root = RAW_DIR / "nltk_data"
    path = download_file(
        f"https://raw.githubusercontent.com/nltk/nltk_data/{WORDNET_REVISION}/packages/corpora/wordnet.zip",
        root / "corpora" / "wordnet.zip",
    )
    if str(root) not in nltk.data.path:
        nltk.data.path.insert(0, str(root))
    wordnet.ensure_loaded()
    return path


def tokenization_comparison(train, test):
    """Mỗi từ vựng được tạo từ train. OOV tính theo lượt token của test."""
    punkt_trainer = PunktTrainer()
    for text in train:
        punkt_trainer.train(text, finalize=False)
    punkt_trainer.finalize_training()
    sentence = PunktSentenceTokenizer(punkt_trainer.get_params())

    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
    bpe = Tokenizer(models.BPE(unk_token="[UNK]"))
    bpe.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    bpe.train_from_iterator(train, trainer=trainers.BpeTrainer(
        vocab_size=8000, min_frequency=2, special_tokens=["[UNK]"],
        initial_alphabet=pre_tokenizers.ByteLevel.alphabet(), show_progress=False,
    ))
    tokenizers = {
        "Word": words,
        "Sentence": lambda t: [part for part in sentence.tokenize(t) if words(part)],
        "Character": lambda t: [c for c in t if not c.isspace()],
        "Byte-level BPE": lambda t: bpe.encode(t).tokens,
    }
    rows = []
    for name, tokenize in tokenizers.items():
        a = [tokenize(t) for t in train]
        b = [tokenize(t) for t in test]
        vocab = {t for doc in a for t in doc}
        if name == "Byte-level BPE":
            vocab = set(bpe.get_vocab())
        n_test = sum(map(len, b))
        oov = sum(t not in vocab or t == "[UNK]" for doc in b for t in doc)
        rows.append({
            "level": name, "vocab": len(vocab), "train_tokens_per_doc": np.mean(list(map(len, a))),
            "test_tokens_per_doc": n_test/len(b), "test_tokens": n_test, "test_oov": oov,
            "oov_pct": 100*oov/n_test,
        })
    return pd.DataFrame(rows), bpe


def use_stopwords(tokens):
    return [t for t in tokens if t not in STOPWORDS]


def stemmers():
    wordnet_path()
    return {
        "Gốc": lambda t: t,
        "Porter": lru_cache(maxsize=None)(PorterStemmer().stem),
        "Snowball": lru_cache(maxsize=None)(SnowballStemmer("english").stem),
        "WordNet (noun)": lru_cache(maxsize=None)(WordNetLemmatizer().lemmatize),
    }


def collision_details(vocab, transform):
    buckets = Counter(map(transform, vocab))
    return {
        "original_types": len(vocab), "output_types": len(buckets),
        "collision_pct": 100*sum(n for n in buckets.values() if n > 1)/len(vocab),
        "vocab_reduction_pct": 100*(1-len(buckets)/len(vocab)),
    }


def bow():
    return CountVectorizer(tokenizer=str.split, token_pattern=None, lowercase=False)


def tfidf(n=1):
    return TfidfVectorizer(
        tokenizer=str.split, token_pattern=None, lowercase=False, ngram_range=(1, n),
        min_df=2, sublinear_tf=True, dtype=np.float32,
    )


def binary_word_mi(matrix, y):
    """MI(X_t;Y) cho X_t=1 nếu từ t xuất hiện trong tài liệu. Đơn vị nat."""
    presence = (matrix > 0).astype(np.int64)
    total = np.asarray(presence.sum(axis=0)).ravel()
    n = len(y)
    result = np.zeros(matrix.shape[1], dtype=float)
    for label in np.unique(y):
        mask = np.asarray(y == label)
        hits = np.asarray(presence[mask].sum(axis=0)).ravel()
        for observed, count in [(hits, total), (mask.sum()-hits, n-total)]:
            p = observed / n
            expected = count * mask.sum() / n**2
            ratio = np.divide(p, expected, out=np.ones_like(p), where=expected > 0)
            result += xlogy(p, np.where(p > 0, ratio, 1))
    return result


def compare_word_transforms(tokenized, y, family):
    """So sánh trên cùng 5 fold. Fit lại từ vựng và mô hình cho từng fold."""
    if family == "stopwords":
        variants = {"Gốc": " ".join, "Bỏ stopwords": lambda t: " ".join(use_stopwords(t))}
        make_vectorizer, model = bow, MultinomialNB(alpha=1)
    elif family == "stems":
        variants = {
            name: lambda tokens, f=transform: " ".join(map(f, tokens))
            for name, transform in stemmers().items()
        }
        make_vectorizer, model = tfidf, LogisticRegression(max_iter=1000, random_state=SEED)
    else:
        raise ValueError(f"Nhóm thí nghiệm không hỗ trợ: {family}")
    folds = list(StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED).split(tokenized, y))
    rows = []
    for name, transform in variants.items():
        documents = np.array([transform(t) for t in tokenized], dtype=object)
        for fold, (fit, valid) in enumerate(folds, start=1):
            start = perf_counter()
            vectorizer = make_vectorizer()
            a = vectorizer.fit_transform(documents[fit])
            b = vectorizer.transform(documents[valid])
            pred = clone(model).fit(a, y[fit]).predict(b)
            rows.append({
                "variant": name, "fold": fold, "vocab": a.shape[1],
                "f1_macro": f1_score(y[valid], pred, average="macro"),
                "accuracy": accuracy_score(y[valid], pred), "seconds": perf_counter()-start,
            })
    return pd.DataFrame(rows)


def mean_word2vec(a, b):
    import torch
    from torch import nn
    from torch.nn import functional as F

    # Skip-gram negative sampling. Giữ khoảng cách trong câu khi lọc từ hiếm.
    torch.set_num_threads(2)
    torch.manual_seed(SEED)
    rng = np.random.default_rng(SEED)
    counts = Counter(token for doc in a for token in doc)
    vocab = sorted(t for t, count in counts.items() if count >= 2)
    lookup = {token: i for i, token in enumerate(vocab)}
    cases = []
    for doc in a:
        ids = np.array([lookup.get(t, -1) for t in doc], dtype=np.int32)
        for offset in (1, 2, 3):
            if len(ids) <= offset:
                continue
            paired = np.column_stack([ids[:-offset], ids[offset:]])
            cases.append(paired[(paired >= 0).all(axis=1)])
    pairs = np.concatenate(cases)
    # Học cả ngữ cảnh trái và phải.
    pairs = np.concatenate([pairs, pairs[:, ::-1]])
    max_pairs = 450_000
    if len(pairs) > max_pairs:
        pairs = pairs[rng.choice(len(pairs), max_pairs, replace=False)]
    pairs = torch.from_numpy(pairs.astype(np.int64))
    probability = torch.tensor([counts[t] ** .75 for t in vocab], dtype=torch.float32)
    dim = 64
    centers = nn.Embedding(len(vocab), dim, sparse=True)
    contexts = nn.Embedding(len(vocab), dim, sparse=True)
    nn.init.uniform_(centers.weight, -0.5 / dim, 0.5 / dim)
    nn.init.zeros_(contexts.weight)
    optimizer = torch.optim.SparseAdam([centers.weight, contexts.weight], lr=.015)
    losses = []
    for _ in range(5):
        running = 0.0
        for indices in torch.randperm(len(pairs)).split(2048):
            center, context = pairs[indices].T
            negatives = torch.multinomial(probability, len(indices) * 5, replacement=True).reshape(-1, 5)
            hit = negatives == context[:, None]
            while hit.any():
                negatives[hit] = torch.multinomial(probability, int(hit.sum()), replacement=True)
                hit = negatives == context[:, None]
            target = centers(center)
            pos = (target * contexts(context)).sum(dim=1)
            neg = (target[:, None, :] * contexts(negatives)).sum(dim=2)
            loss = -(F.logsigmoid(pos) + F.logsigmoid(-neg).sum(dim=1)).mean()
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            running += float(loss.detach()) * len(indices)
        losses.append(running / len(pairs))
    embedding = centers.weight.detach().numpy()

    def encode(docs):
        vectors = np.zeros((len(docs), dim), dtype=np.float32)
        for i, doc in enumerate(docs):
            own = [lookup[t] for t in doc if t in lookup]
            if own:
                vectors[i] = embedding[own].mean(axis=0)
        return normalize(vectors)

    return encode(a), encode(b), len(vocab), pd.DataFrame({
        "epoch": range(1, 6), "positive_pairs_per_epoch": len(pairs), "mean_loss": losses,
    })


def pair_indices(y, n_pairs=3000):
    """Dùng cùng cặp cho mọi biểu diễn, chọn lớp/cặp lớp đồng đều."""
    rng = np.random.default_rng(SEED)
    groups = [np.flatnonzero(y == label) for label in np.unique(y)]
    between = list(combinations(range(len(groups)), 2))
    same = [rng.choice(groups[i], size=2, replace=False) for i in rng.integers(len(groups), size=n_pairs)]
    different = [(rng.choice(groups[i]), rng.choice(groups[j]))
                 for i, j in (between[k] for k in rng.integers(len(between), size=n_pairs))]
    return np.asarray(same), np.asarray(different)


def row_cosines(matrix, pairs):
    matrix = normalize(matrix)
    a, b = matrix[pairs[:, 0]], matrix[pairs[:, 1]]
    if sparse.issparse(matrix):
        return np.asarray(a.multiply(b).sum(axis=1)).ravel()
    return np.einsum("ij,ij->i", a, b)


def label_silhouette(matrix, y):
    return float(silhouette_score(matrix, y, metric="cosine"))


def minilm_embeddings(texts, batch_size=32):
    """Biểu diễn cố định theo cấu hình model card, không fine-tune."""
    import torch

    # encode dùng show_progress_bar=False, nên không cần widget tiến độ.
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="IProgress not found.*")
        from sentence_transformers import SentenceTransformer

    torch.set_num_threads(2)
    model = SentenceTransformer(
        str(minilm_files()), device="cpu", local_files_only=True,
        model_kwargs={"use_safetensors": True},
    )
    token_ids = model.tokenizer(list(texts), truncation=False, verbose=False)["input_ids"]
    truncated = np.array([len(ids) > model.max_seq_length for ids in token_ids])
    matrix = model.encode(list(texts), batch_size=batch_size, show_progress_bar=False, normalize_embeddings=True)
    assert matrix.shape == (len(texts), 384) and np.isfinite(matrix).all()
    return matrix, truncated, model.max_seq_length
