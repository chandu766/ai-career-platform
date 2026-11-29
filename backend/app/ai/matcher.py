"""Semantic similarity: sentence-transformers with TF-IDF fallback."""
from __future__ import annotations

from typing import List, Tuple

import numpy as np

from app.core.config import settings

_MODEL = None
_MODEL_NAME: str | None = None


def _load_model():
    global _MODEL, _MODEL_NAME
    if _MODEL is not None:
        return _MODEL
    try:
        from sentence_transformers import SentenceTransformer
        _MODEL = SentenceTransformer(settings.embed_model)
        _MODEL_NAME = settings.embed_model
    except Exception:  # noqa: BLE001
        _MODEL = None
        _MODEL_NAME = None
    return _MODEL


def _embed(texts: List[str]) -> np.ndarray:
    model = _load_model()
    if model is not None:
        return np.asarray(model.encode(texts, normalize_embeddings=True))
    # TF-IDF + L2 normalize fallback (deterministic, no download)
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.preprocessing import normalize
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=1, max_df=0.95)
    X = vec.fit_transform(texts)
    return normalize(X)


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Cosine sim between two 1D/2D vectors. Returns float in [-1, 1]."""
    if a.ndim == 2:
        a = a[0]
    if b.ndim == 2:
        b = b[0]
    denom = (np.linalg.norm(a) * np.linalg.norm(b)) or 1e-9
    return float(np.dot(a, b) / denom)


def embed_pair(resume_text: str, job_text: str) -> Tuple[float, str]:
    """Embed both texts and return (cosine_sim, model_used)."""
    resume_text = (resume_text or "").strip()[:8000]
    job_text = (job_text or "").strip()[:8000]
    if not resume_text or not job_text:
        return 0.0, _MODEL_NAME or "tfidf-fallback"
    vecs = _embed([resume_text, job_text])
    return cosine_similarity(*vecs), _MODEL_NAME or "tfidf-fallback"
