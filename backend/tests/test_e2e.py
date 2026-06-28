"""E2E：上传 → 问答 → 溯源"""

import pytest

from tests.conftest import TEST_KB_ID


@pytest.mark.asyncio
async def test_upload_and_chat(client, auth_headers):
    content = "产品A价格100元。企业版知识库年费1200元。".encode("utf-8")
    files = {"file": ("product.txt", content, "text/plain")}
    data = {"knowledge_base_id": str(TEST_KB_ID)}
    upload = await client.post(
        "/api/v1/documents/upload",
        headers=auth_headers,
        files=files,
        data=data,
    )
    assert upload.status_code == 200
    assert upload.json()["status"] == "done"

    chat = await client.post(
        "/api/v1/chat/completions",
        headers=auth_headers,
        json={
            "message": "产品A价格多少",
            "knowledge_base_id": str(TEST_KB_ID),
            "stream": False,
        },
    )
    assert chat.status_code == 200
    body = chat.json()
    assert body["refused"] is False or "100" in body.get("answer", "")


@pytest.mark.asyncio
async def test_refusal_without_data(client, auth_headers):
    chat = await client.post(
        "/api/v1/chat/completions",
        headers=auth_headers,
        json={
            "message": "2025年营收是多少",
            "knowledge_base_id": str(TEST_KB_ID),
            "stream": False,
        },
    )
    assert chat.status_code == 200
    body = chat.json()
    assert body["refused"] is True or "未在知识库" in body.get("answer", "")
