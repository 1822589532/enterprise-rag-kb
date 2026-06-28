"""应用配置 — pydantic-settings 读取 .env"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_NAME: str = "ZhiZhiKB"
    APP_ENV: str = "development"
    SECRET_KEY: str = "change-me-in-production"
    API_PREFIX: str = "/api/v1"

    DATABASE_URL: str = "sqlite+aiosqlite:///./zhizhikb.db"
    REDIS_URL: str = "redis://localhost:6379/0"

    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET: str = "documents"
    MINIO_SECURE: bool = False

    MILVUS_URI: str = "http://localhost:19530"
    MILVUS_COLLECTION: str = "kb_chunks"
    USE_INMEMORY_VECTOR: bool = True

    EMBEDDING_MODEL: str = "BAAI/bge-m3"
    EMBEDDING_DEVICE: str = "cpu"
    EMBEDDING_DIM: int = 384
    RERANK_MODEL: str = "BAAI/bge-reranker-v2-m3"

    LLM_PRIMARY: str = "openai/qwen-plus"
    LLM_PRIMARY_API_BASE: str = ""
    LLM_PRIMARY_API_KEY: str = ""

    LLM_SECONDARY: str = "openai/lobster-chat"
    LLM_SECONDARY_API_BASE: str = ""
    LLM_SECONDARY_API_KEY: str = ""

    LLM_PRIVATE: str = "openai/finetuned-medical"
    LLM_PRIVATE_API_BASE: str = ""
    LLM_PRIVATE_API_KEY: str = ""

    LLM_FALLBACK: str = "openai/cclawd-general"
    LLM_FALLBACK_API_BASE: str = ""
    LLM_FALLBACK_API_KEY: str = ""

    USE_MOCK_LLM: bool = True

    RERANK_SCORE_THRESHOLD: float = 0.35
    CITATION_SUPPORT_THRESHOLD: float = 0.45
    MONTHLY_TOKEN_BUDGET: int = 1_000_000
    REFUSAL_MESSAGE: str = "未在知识库中找到相关信息"

    NEO4J_URI: str = "bolt://localhost:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "change-me"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
