"""认证 API"""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import create_access_token, hash_password, verify_password
from app.core.deps import get_current_user
from app.models import Tenant, User, KnowledgeBase
from app.schemas import LoginRequest, TokenResponse, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])

DEMO_TENANT_ID = uuid.UUID("11111111-1111-1111-1111-111111111111")
DEMO_KB_ID = uuid.UUID("22222222-2222-2222-2222-222222222222")


async def ensure_demo_seed(db: AsyncSession) -> None:
    tenant = await db.get(Tenant, DEMO_TENANT_ID)
    if not tenant:
        tenant = Tenant(id=DEMO_TENANT_ID, name="演示租户", slug="demo")
        db.add(tenant)
    result = await db.execute(select(User).where(User.email == "admin@demo.com"))
    if not result.scalar_one_or_none():
        db.add(
            User(
                tenant_id=DEMO_TENANT_ID,
                email="admin@demo.com",
                hashed_password=hash_password("admin123"),
                full_name="管理员",
                role="admin",
            )
        )
    kb = await db.get(KnowledgeBase, DEMO_KB_ID)
    if not kb:
        db.add(
            KnowledgeBase(
                id=DEMO_KB_ID,
                tenant_id=DEMO_TENANT_ID,
                name="默认知识库",
                description="医疗与营销演示文档",
            )
        )
    await db.flush()


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)):
    await ensure_demo_seed(db)
    result = await db.execute(select(Tenant).where(Tenant.slug == body.tenant_slug))
    tenant = result.scalar_one_or_none()
    if not tenant:
        raise HTTPException(status_code=404, detail="租户不存在")

    result = await db.execute(
        select(User).where(User.tenant_id == tenant.id, User.email == body.email)
    )
    user = result.scalar_one_or_none()
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="邮箱或密码错误")

    token = create_access_token({"sub": str(user.id), "tenant_id": str(tenant.id), "role": user.role})
    return TokenResponse(access_token=token)


@router.get("/me", response_model=UserOut)
async def me(user: User = Depends(get_current_user)):
    return user
