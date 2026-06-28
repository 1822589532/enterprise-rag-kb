"""BM25 稀疏检索"""

from rank_bm25 import BM25Okapi

from app.services.ingestion.indexer import VectorRecord, get_vector_store


def tokenize(text: str) -> list[str]:
    import re
    tokens = re.findall(r"[\w\u4e00-\u9fff]+", text.lower())
    chars = [c for c in text if "\u4e00" <= c <= "\u9fff"]
    return tokens + chars


def bm25_search(
    tenant_id: str,
    query: str,
    top_k: int = 20,
) -> list[tuple[VectorRecord, float]]:
    store = get_vector_store()
    records = store.get_all_texts(tenant_id)
    if not records:
        return []

    corpus = [tokenize(r.text) for r in records]
    bm25 = BM25Okapi(corpus)
    scores = bm25.get_scores(tokenize(query))
    ranked = sorted(zip(records, scores), key=lambda x: x[1], reverse=True)
    return [(r, float(s)) for r, s in ranked[:top_k] if s > 0]
