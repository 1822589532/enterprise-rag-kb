"""Dense 向量检索"""

from app.services.ingestion.embedder import Embedder
from app.services.ingestion.indexer import VectorRecord, get_vector_store


def dense_search(
    tenant_id: str,
    query: str,
    top_k: int = 20,
    embedder: Embedder | None = None,
) -> list[tuple[VectorRecord, float]]:
    emb = embedder or Embedder()
    query_vec = emb.embed(query)
    return get_vector_store().search(tenant_id, query_vec, top_k=top_k)
