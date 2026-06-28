"""向量存储 — 内存实现 + Milvus 可选"""

from dataclasses import dataclass, field
from threading import Lock
from typing import Protocol
from uuid import UUID

import numpy as np

from app.core.config import settings
from app.services.ingestion.embedder import Embedder, cosine_similarity


@dataclass
class VectorRecord:
    chunk_id: str
    tenant_id: str
    document_id: str
    doc_title: str
    text: str
    page: int
    embedding: list[float] = field(default_factory=list)


class VectorStore(Protocol):
    def upsert(self, records: list[VectorRecord]) -> None: ...
    def delete_by_document(self, tenant_id: str, document_id: str) -> None: ...
    def search(
        self, tenant_id: str, query_embedding: list[float], top_k: int = 20, kb_id: str | None = None
    ) -> list[tuple[VectorRecord, float]]: ...
    def get_all_texts(self, tenant_id: str, kb_id: str | None = None) -> list[VectorRecord]: ...


class InMemoryVectorStore:
    def __init__(self):
        self._records: list[VectorRecord] = []
        self._lock = Lock()

    def upsert(self, records: list[VectorRecord]) -> None:
        with self._lock:
            ids = {r.chunk_id for r in records}
            self._records = [r for r in self._records if r.chunk_id not in ids]
            self._records.extend(records)

    def delete_by_document(self, tenant_id: str, document_id: str) -> None:
        with self._lock:
            self._records = [
                r for r in self._records if not (r.tenant_id == tenant_id and r.document_id == document_id)
            ]

    def search(
        self, tenant_id: str, query_embedding: list[float], top_k: int = 20, kb_id: str | None = None
    ) -> list[tuple[VectorRecord, float]]:
        with self._lock:
            candidates = [r for r in self._records if r.tenant_id == tenant_id]
        scored = [(r, cosine_similarity(query_embedding, r.embedding)) for r in candidates]
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]

    def get_all_texts(self, tenant_id: str, kb_id: str | None = None) -> list[VectorRecord]:
        with self._lock:
            return [r for r in self._records if r.tenant_id == tenant_id]


_vector_store: VectorStore | None = None


def get_vector_store() -> VectorStore:
    global _vector_store
    if _vector_store is None:
        if settings.USE_INMEMORY_VECTOR:
            _vector_store = InMemoryVectorStore()
        else:
            _vector_store = InMemoryVectorStore()  # Milvus 适配器 Phase-2
    return _vector_store


class Indexer:
    def __init__(self, store: VectorStore | None = None, embedder: Embedder | None = None):
        self.store = store or get_vector_store()
        self.embedder = embedder or Embedder()

    def index_chunks(
        self,
        tenant_id: UUID,
        document_id: UUID,
        doc_title: str,
        chunks: list,
    ) -> int:
        texts = [c.text for c in chunks]
        embeddings = self.embedder.embed_batch(texts)
        records = [
            VectorRecord(
                chunk_id=str(chunk.id),
                tenant_id=str(tenant_id),
                document_id=str(document_id),
                doc_title=doc_title,
                text=chunk.text,
                page=chunk.page,
                embedding=emb,
            )
            for chunk, emb in zip(chunks, embeddings)
        ]
        self.store.upsert(records)
        return len(records)
