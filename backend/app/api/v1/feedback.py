"""反馈与审计 API"""

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user, require_role
from app.models import AuditLog, Conversation, Document, Feedback, Message, User
from app.schemas import AuditLogOut, FeedbackRequest, StatsOut
from app.services.feedback.collector import FeedbackCollector

router = APIRouter(tags=["feedback"])


@router.post("/feedback")
async def submit_feedback(
    body: FeedbackRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    fb = Feedback(
        tenant_id=user.tenant_id,
        user_id=user.id,
        message_id=body.message_id,
        rating=body.rating,
        comment=body.comment,
    )
    db.add(fb)

    collector = FeedbackCollector()
    collector.record(
        str(user.tenant_id),
        body.rating,
        body.question,
        body.answer,
        body.comment,
    )
    await db.flush()
    return {"ok": True}


@router.get("/audit/logs", response_model=list[AuditLogOut])
async def audit_logs(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("admin")),
):
    result = await db.execute(
        select(AuditLog)
        .where(AuditLog.tenant_id == user.tenant_id)
        .order_by(AuditLog.created_at.desc())
        .limit(100)
    )
    logs = result.scalars().all()
    return [
        AuditLogOut(
            id=log.id,
            action=log.action,
            question=log.question,
            answer=log.answer,
            created_at=log.created_at.isoformat() if log.created_at else None,
        )
        for log in logs
    ]


@router.get("/stats", response_model=StatsOut)
async def stats(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    doc_count = await db.scalar(
        select(func.count()).select_from(Document).where(
            Document.tenant_id == user.tenant_id, Document.is_deleted.is_(False)
        )
    )
    conv_count = await db.scalar(
        select(func.count()).select_from(Conversation).where(Conversation.tenant_id == user.tenant_id)
    )
    fb_count = await db.scalar(
        select(func.count()).select_from(Feedback).where(Feedback.tenant_id == user.tenant_id)
    )
    collector = FeedbackCollector()
    return StatsOut(
        document_count=doc_count or 0,
        conversation_count=conv_count or 0,
        feedback_count=fb_count or 0,
        bad_case_count=collector.count_bad_cases(),
    )
