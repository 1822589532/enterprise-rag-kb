"""文档管理 API"""

import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models import Document, KnowledgeBase, User
from app.schemas import DocumentOut, UploadResponse
from app.workers.tasks import process_document

router = APIRouter(prefix="/documents", tags=["documents"])

ALLOWED_EXT = {".pdf", ".docx", ".xlsx", ".txt"}


@router.post("/upload", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    knowledge_base_id: uuid.UUID = Form(...),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    ext = "." + file.filename.rsplit(".", 1)[-1].lower() if file.filename and "." in file.filename else ""
    if ext not in ALLOWED_EXT:
        raise HTTPException(status_code=400, detail=f"不支持的文件格式: {ext}")

    kb = await db.get(KnowledgeBase, knowledge_base_id)
    if not kb or kb.tenant_id != user.tenant_id:
        raise HTTPException(status_code=404, detail="知识库不存在")

    data = await file.read()
    task_id = str(uuid.uuid4())
    doc = Document(
        tenant_id=user.tenant_id,
        knowledge_base_id=knowledge_base_id,
        filename=file.filename or "unknown",
        mime_type=file.content_type,
        status="pending",
        task_id=task_id,
        storage_path=f"{user.tenant_id}/{task_id}/{file.filename}",
    )
    db.add(doc)
    await db.flush()

    await process_document(db, doc.id, data, doc.filename, doc.mime_type)
    await db.refresh(doc)
    return UploadResponse(document_id=doc.id, task_id=task_id, status=doc.status)


@router.get("", response_model=list[DocumentOut])
async def list_documents(
    knowledge_base_id: uuid.UUID | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    q = select(Document).where(Document.tenant_id == user.tenant_id, Document.is_deleted.is_(False))
    if knowledge_base_id:
        q = q.where(Document.knowledge_base_id == knowledge_base_id)
    result = await db.execute(q.order_by(Document.created_at.desc()))
    docs = result.scalars().all()
    return [
        DocumentOut(
            id=d.id,
            filename=d.filename,
            mime_type=d.mime_type,
            status=d.status,
            task_id=d.task_id,
            page_count=d.page_count,
            chunk_count=d.chunk_count,
            error_message=d.error_message,
            created_at=d.created_at.isoformat() if d.created_at else None,
        )
        for d in docs
    ]


@router.delete("/{document_id}")
async def delete_document(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    doc = await db.get(Document, document_id)
    if not doc or doc.tenant_id != user.tenant_id:
        raise HTTPException(status_code=404, detail="文档不存在")
    doc.is_deleted = True
    doc.status = "deleted"
    from app.services.ingestion.indexer import get_vector_store

    get_vector_store().delete_by_document(str(user.tenant_id), str(document_id))
    return {"ok": True}
