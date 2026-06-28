"""认证与租户隔离测试"""

import pytest


@pytest.mark.asyncio
async def test_login(client):
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@demo.com", "password": "admin123", "tenant_slug": "demo"},
    )
    assert resp.status_code == 200
    assert "access_token" in resp.json()


@pytest.mark.asyncio
async def test_health(client):
    resp = await client.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_me(auth_headers, client):
    resp = await client.get("/api/v1/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["email"] == "admin@demo.com"
