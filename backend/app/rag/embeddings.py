from functools import lru_cache
import numpy as np
from app.core.config import settings

@lru_cache(maxsize=1)
def model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(settings.embedding_model)

def embed(texts: list[str]) -> list[list[float]]:
    vectors = model().encode(texts, normalize_embeddings=True)
    return np.asarray(vectors, dtype=float).tolist()

def cosine_similarity(a: list[float], b: list[float]) -> float:
    a, b = np.asarray(a), np.asarray(b)
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    return float(np.dot(a, b) / denom) if denom else 0.0
