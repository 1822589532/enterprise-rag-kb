"""智知库 FastAPI 应用入口"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import api_router
from app.core.config import settings
from app.core.database import init_db
from app.services.ingestion.reindex import reindex_all_chunks


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    if settings.USE_INMEMORY_VECTOR:
        count = await reindex_all_chunks()
        if count:
            print(f"[ZhiZhiKB] reindexed {count} chunks into memory vector store")
    yield


app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_PREFIX)


@app.get("/")
async def root():
    return {"app": settings.APP_NAME, "docs": "/docs"}
