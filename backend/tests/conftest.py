"""pytest 配置与 fixtures"""

import os
import uuid

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"
os.environ["USE_INMEMORY_VECTOR"] = "true"
os.environ["USE_MOCK_LLM"] = "true"

from app.core.database import Base, get_db
from app.core.security import hash_password
from app.main import app
from app.models import KnowledgeBase, Tenant, User

TEST_TENANT_ID = uuid.UUID("11111111-1111-1111-1111-111111111111")
TEST_KB_ID = uuid.UUID("22222222-2222-2222-2222-222222222222")
TEST_TENANT_B = uuid.UUID("33333333-3333-3333-3333-333333333333")


@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as session:
        tenant = Tenant(id=TEST_TENANT_ID, name="测试租户", slug="demo")
        kb = KnowledgeBase(id=TEST_KB_ID, tenant_id=TEST_TENANT_ID, name="测试KB", description="")
        user = User(
            tenant_id=TEST_TENANT_ID,
            email="admin@demo.com",
            hashed_password=hash_password("admin123"),
            full_name="Admin",
            role="admin",
        )
        session.add_all([tenant, kb, user])
        await session.commit()
        await session.refresh(user)

        async def override_get_db():
            async with session_factory() as s:
                yield s
                await s.commit()

        app.dependency_overrides[get_db] = override_get_db
        yield session, user
        app.dependency_overrides.clear()

    await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def auth_headers(client):
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@demo.com", "password": "admin123", "tenant_slug": "demo"},
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
