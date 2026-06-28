"""Guardrails 测试"""

from app.core.config import settings
from app.services.generation.guardrails import answer_supported_by_chunks, should_refuse
from app.services.retrieval.types import RetrievalResult


def test_should_refuse_empty():
    assert should_refuse([]) is True


def test_citation_support():
    chunks = [
        RetrievalResult("c1", "d1", "手册", "产品A价格100元", 1, 0.9, "产品A价格100元"),
    ]
    assert answer_supported_by_chunks("产品A价格为100元", chunks, threshold=0.3)
    assert not answer_supported_by_chunks("2025年营收5000万", chunks, threshold=0.72)


def test_refusal_message():
    assert settings.REFUSAL_MESSAGE == "未在知识库中找到相关信息"
