"""混合检索管道 — Dense + BM25 → RRF → Rerank"""

from app.core.config import settings
from app.services.ingestion.indexer import VectorRecord
from app.services.retrieval.dense import dense_search
from app.services.retrieval.fusion import reciprocal_rank_fusion
from app.services.retrieval.db_fallback import retrieve_from_db
from app.services.retrieval.reranker import rerank
from app.services.retrieval.sparse import bm25_search
from app.services.retrieval.types import RetrievalResult


class RetrievalPipeline:
    def __init__(self, score_threshold: float | None = None):
        self.score_threshold = score_threshold or settings.RERANK_SCORE_THRESHOLD

    def retrieve(self, tenant_id: str, query: str, top_n: int = 5) -> list[RetrievalResult]:
        dense = dense_search(tenant_id, query, top_k=20)
        sparse = bm25_search(tenant_id, query, top_k=20)
        fused = reciprocal_rank_fusion([dense, sparse])
        reranked = rerank(query, fused, top_n=top_n)

        results: list[RetrievalResult] = []
        for record, score in reranked:
            if score < self.score_threshold:
                continue
            results.append(
                RetrievalResult(
                    chunk_id=record.chunk_id,
                    doc_id=record.document_id,
                    doc_title=record.doc_title,
                    text=record.text,
                    page=record.page,
                    score=score,
                    excerpt=record.text[:200],
                )
            )
        if not results:
            results = retrieve_from_db(tenant_id, query, top_n=top_n)
        elif len(results) < top_n:
            # 补充 DB 检索结果，避免向量库遗漏关键 chunk
            db_hits = retrieve_from_db(tenant_id, query, top_n=top_n)
            seen = {r.chunk_id for r in results}
            for hit in db_hits:
                if hit.chunk_id not in seen:
                    results.append(hit)
                    seen.add(hit.chunk_id)
        return results[:top_n]
