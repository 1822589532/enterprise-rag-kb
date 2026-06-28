"""SSE 流式问答 API"""

import json
import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sse_starlette.sse import EventSourceResponse

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models import AuditLog, Conversation, Message, User
from app.schemas import ChatRequest
from app.services.generation.graph import RAGOrchestrator
from app.services.generation.memory import memory

router = APIRouter(prefix="/chat", tags=["chat"])
orchestrator = RAGOrchestrator()


@router.post("/completions")
async def chat_completions(
    body: ChatRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    conv_id = body.conversation_id
    if not conv_id:
        conv = Conversation(
            tenant_id=user.tenant_id,
            user_id=user.id,
            knowledge_base_id=body.knowledge_base_id,
            title=body.message[:50],
        )
        db.add(conv)
        await db.flush()
        conv_id = conv.id
    else:
        conv = await db.get(Conversation, conv_id)
        if not conv or conv.tenant_id != user.tenant_id:
            conv = Conversation(
                tenant_id=user.tenant_id,
                user_id=user.id,
                knowledge_base_id=body.knowledge_base_id,
                title=body.message[:50],
            )
            db.add(conv)
            await db.flush()
            conv_id = conv.id

    memory.append(str(conv_id), "user", body.message)

    async def event_generator():
        final_data = {}
        async for event in orchestrator.stream(str(user.tenant_id), body.message):
            yield {"event": event["type"], "data": json.dumps(event["data"], ensure_ascii=False)}
            if event["type"] == "done":
                final_data = event["data"]

        msg = Message(
            conversation_id=conv_id,
            role="assistant",
            content=final_data.get("answer", ""),
            sources={"items": final_data.get("sources", [])},
            route=final_data.get("route"),
            refused=final_data.get("refused", False),
            tokens_used=final_data.get("tokens_used", 0),
        )
        db.add(msg)
        audit = AuditLog(
            tenant_id=user.tenant_id,
            user_id=user.id,
            action="chat",
            question=body.message,
            answer=final_data.get("answer"),
            sources={"items": final_data.get("sources", [])},
        )
        db.add(audit)
        await db.flush()

        done_payload = {**final_data, "conversation_id": str(conv_id)}
        yield {"event": "done", "data": json.dumps(done_payload, ensure_ascii=False)}

    if body.stream:
        return EventSourceResponse(event_generator())

    state = await orchestrator.run(str(user.tenant_id), body.message)
    return {
        "conversation_id": str(conv_id),
        "answer": state.answer,
        "sources": [
            {
                "doc_id": c.doc_id,
                "chunk_id": c.chunk_id,
                "doc_title": c.doc_title,
                "page": c.page,
                "score": c.score,
                "excerpt": c.excerpt,
            }
            for c in state.chunks
        ],
        "route": state.route,
        "refused": state.refused,
        "tokens_used": state.tokens_used,
    }
