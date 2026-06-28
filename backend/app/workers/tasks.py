"""文档处理异步任务"""

import uuid
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Chunk, Document
from app.services.graph.lightrag_adapter import get_graph_store
from app.services.ingestion.chunker import chunk_blocks
from app.services.ingestion.indexer import Indexer
from app.services.ingestion.parser import parse_document

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


async def process_document(
    db: AsyncSession,
    document_id: uuid.UUID,
    file_data: bytes,
    filename: str,
    mime_type: str | None,
) -> None:
    result = await db.execute(select(Document).where(Document.id == document_id))
    doc = result.scalar_one()
    doc.status = "processing"
    await db.flush()

    try:
        blocks = parse_document(file_data, filename, mime_type)
        chunks = chunk_blocks(blocks)
        graph = get_graph_store()
        for block in blocks:
            graph.extract_and_store(str(doc.tenant_id), block.text)

        db_chunks: list[Chunk] = []
        for c in chunks:
            chunk = Chunk(
                tenant_id=doc.tenant_id,
                document_id=doc.id,
                chunk_index=c.chunk_index,
                level=c.level,
                text=c.text,
                page=c.page,
                token_count=c.token_count,
                vector_id=str(uuid.uuid4()),
            )
            db.add(chunk)
            db_chunks.append(chunk)

        await db.flush()

        for chunk in db_chunks:
            chunk.vector_id = str(chunk.id)

        indexer = Indexer()
        indexed = indexer.index_chunks(doc.tenant_id, doc.id, doc.filename, db_chunks)

        doc.status = "done"
        doc.chunk_count = indexed
        doc.page_count = max((b.page for b in blocks), default=1)
    except Exception as e:
        doc.status = "failed"
        doc.error_message = str(e)

    await db.flush()
