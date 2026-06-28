"""启动时从 DB 重建内存向量索引"""

from sqlalchemy import select

from app.core.database import async_session_factory
from app.models import Chunk, Document
from app.services.ingestion.indexer import Indexer, get_vector_store


async def reindex_all_chunks() -> int:
    """将 DB 中所有 chunk 同步到向量库（dev InMemory 模式）"""
    store = get_vector_store()
    indexer = Indexer(store=store)
    total = 0

    async with async_session_factory() as session:
        result = await session.execute(
            select(Chunk, Document.filename)
            .join(Document, Chunk.document_id == Document.id)
            .where(Document.is_deleted.is_(False))
        )
        rows = result.all()

    # 按文档分组索引
    by_doc: dict = {}
    for chunk, filename in rows:
        by_doc.setdefault(chunk.document_id, {"tenant_id": chunk.tenant_id, "filename": filename, "chunks": []})
        by_doc[chunk.document_id]["chunks"].append(chunk)

    for doc_id, info in by_doc.items():
        total += indexer.index_chunks(info["tenant_id"], doc_id, info["filename"], info["chunks"])

    return total
