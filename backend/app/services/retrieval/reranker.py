"""Cross-Encoder 风格重排序（MVP：关键词重叠 + RRF 分数）"""

import re

from app.services.ingestion.indexer import VectorRecord


def _keyword_overlap(query: str, text: str) -> float:
    q_tokens = set(re.findall(r"[\w\u4e00-\u9fff]+", query.lower()))
    t_tokens = set(re.findall(r"[\w\u4e00-\u9fff]+", text.lower()))
    q_chars = {c for c in query if "\u4e00" <= c <= "\u9fff"}
    t_chars = {c for c in text if "\u4e00" <= c <= "\u9fff"}
    q_all, t_all = q_tokens | q_chars, t_tokens | t_chars
    if not q_all:
        return 0.0
    return len(q_all & t_all) / len(q_all)


def rerank(
    query: str,
    candidates: list[tuple[VectorRecord, float]],
    top_n: int = 5,
) -> list[tuple[VectorRecord, float]]:
    scored: list[tuple[VectorRecord, float]] = []
    for record, rrf_score in candidates:
        overlap = _keyword_overlap(query, record.text)
        final = 0.6 * overlap + 0.4 * min(rrf_score * 10, 1.0)
        scored.append((record, final))
    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:top_n]
