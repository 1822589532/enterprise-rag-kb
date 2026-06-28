"""Citation Guardrail — 防幻觉校验"""

import re

from app.core.config import settings
from app.services.retrieval.types import RetrievalResult

_BOILERPLATE = {
    "根据知识库资料",
    "引用来源",
    "相关内容如下",
    "知识库",
    "资料",
    "如下",
}


def _normalize_for_facts(text: str) -> str:
    text = re.sub(r"引用来源[:：].*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\[\d+\]", " ", text)
    return text


def _extract_facts(text: str) -> set[str]:
    text = _normalize_for_facts(text)
    numbers = set(re.findall(r"\d+(?:\.\d+)?", text))
    words = set(re.findall(r"[\w\u4e00-\u9fff]{2,}", text.lower()))
    words -= _BOILERPLATE
    return numbers | words


def answer_supported_by_chunks(
    answer: str,
    chunks: list[RetrievalResult],
    threshold: float | None = None,
) -> bool:
    if not chunks:
        return False
    if settings.REFUSAL_MESSAGE in answer:
        return False

    threshold = threshold or settings.CITATION_SUPPORT_THRESHOLD
    answer_facts = _extract_facts(answer)
    if not answer_facts:
        return True

    context = " ".join(c.text for c in chunks).lower()
    context_facts = _extract_facts(context)
    if not context_facts:
        return False

    overlap = len(answer_facts & context_facts) / len(answer_facts)
    return overlap >= threshold


def should_refuse(chunks: list[RetrievalResult]) -> bool:
    return len(chunks) == 0
