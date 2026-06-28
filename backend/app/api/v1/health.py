"""健康检查"""

from fastapi import APIRouter

from app.core.config import settings
from app.services.llm.litellm_client import LLMClient

router = APIRouter(tags=["health"])


@router.get("/health")
async def health():
    llm = LLMClient()
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "env": settings.APP_ENV,
        "llm_endpoints": llm.configured_endpoint_count(),
        "vector_mode": "inmemory" if settings.USE_INMEMORY_VECTOR else "milvus",
    }
