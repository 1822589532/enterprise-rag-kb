"""向量嵌入 — 轻量 hash embedding（无需下载大模型）"""

import hashlib
import math

import numpy as np

from app.core.config import settings


def _hash_embed(text: str, dim: int) -> list[float]:
    """确定性 hash embedding，测试与 dev 可用"""
    vec = np.zeros(dim, dtype=np.float32)
    for token in text.lower().split():
        h = int(hashlib.md5(token.encode()).hexdigest(), 16)
        idx = h % dim
        vec[idx] += 1.0
    norm = np.linalg.norm(vec)
    if norm > 0:
        vec = vec / norm
    return vec.tolist()


class Embedder:
    def __init__(self, dim: int | None = None):
        self.dim = dim or settings.EMBEDDING_DIM

    def embed(self, text: str) -> list[float]:
        return _hash_embed(text, self.dim)

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        return [self.embed(t) for t in texts]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    va, vb = np.array(a), np.array(b)
    denom = np.linalg.norm(va) * np.linalg.norm(vb)
    if denom == 0:
        return 0.0
    return float(np.dot(va, vb) / denom)
