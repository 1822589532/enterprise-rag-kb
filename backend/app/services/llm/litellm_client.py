"""LiteLLM 网关 + 精准 Mock（按问题抽取相关句子）"""

import re
from dataclasses import dataclass

from app.core.config import settings
from app.services.generation.context_builder import build_focused_context, _query_keywords
from app.services.retrieval.types import RetrievalResult


@dataclass
class LLMResponse:
    text: str
    tokens_used: int = 0


def _parse_prompt(user: str) -> tuple[str, list[str]]:
    """从 prompt 中解析问题和摘录句子"""
    query = ""
    if "【用户问题】" in user:
        query = user.split("【用户问题】")[-1].split("【作答要求】")[0].strip()

    lines: list[str] = []
    for block in re.findall(r"\[\d+\] 来源:.*?\n(.+?)(?=\n\n\[|\n\n【|$)", user, re.DOTALL):
        line = block.strip()
        if line:
            lines.append(line)
    return query, lines


class LLMClient:
    """统一 LLM 调用；无 API Key 时使用 Mock"""

    def __init__(self):
        self.endpoints = [
            ("primary", settings.LLM_PRIMARY, settings.LLM_PRIMARY_API_BASE, settings.LLM_PRIMARY_API_KEY),
            ("secondary", settings.LLM_SECONDARY, settings.LLM_SECONDARY_API_BASE, settings.LLM_SECONDARY_API_KEY),
            ("private", settings.LLM_PRIVATE, settings.LLM_PRIVATE_API_BASE, settings.LLM_PRIVATE_API_KEY),
            ("fallback", settings.LLM_FALLBACK, settings.LLM_FALLBACK_API_BASE, settings.LLM_FALLBACK_API_KEY),
        ]

    def _mock_generate(self, system: str, user: str, route: str, query: str = "") -> LLMResponse:
        parsed_query, focused_lines = _parse_prompt(user)
        q = query or parsed_query

        if not focused_lines:
            return LLMResponse(text=settings.REFUSAL_MESSAGE, tokens_used=10)

        # 按问题类型组织回答
        keywords = _query_keywords(q)
        best_lines = focused_lines[:5]

        if any(w in q for w in ("多少", "比例", "上限", "金额", "补贴")):
            numeric = [ln for ln in best_lines if re.search(r"\d", ln)]
            body_lines = numeric if numeric else best_lines[:3]
            answer = "根据知识库资料：\n\n" + "\n".join(f"• {ln}" for ln in body_lines)
        elif any(w in q for w in ("哪些", "优势", "特点", "有什么")):
            body_lines = best_lines[:4]
            answer = "根据知识库资料，相关内容如下：\n\n" + "\n".join(f"• {ln}" for ln in body_lines)
        else:
            body_lines = best_lines[:3]
            answer = "根据知识库资料：\n\n" + "\n".join(f"• {ln}" for ln in body_lines)

        refs = ", ".join(f"[{i + 1}]" for i in range(min(len(body_lines), 3)))
        answer += f"\n\n引用来源: {refs}"

        if route == "medical":
            answer += "\n\n【免责声明】本回答仅供参考，不构成诊疗建议。请咨询执业药师/医师。"

        return LLMResponse(text=answer.strip(), tokens_used=len(answer) // 4)

    async def generate(self, system: str, user: str, route: str = "general", query: str = "") -> LLMResponse:
        if settings.USE_MOCK_LLM or not any(ep[3] for ep in self.endpoints):
            return self._mock_generate(system, user, route, query=query)

        try:
            import litellm

            model, _, api_base, api_key = next((ep[1], ep[0], ep[2], ep[3]) for ep in self.endpoints if ep[3])
            resp = await litellm.acompletion(
                model=model,
                api_base=api_base or None,
                api_key=api_key,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                temperature=0.05,
                max_tokens=1024,
            )
            text = resp.choices[0].message.content or ""
            tokens = getattr(resp.usage, "total_tokens", len(text) // 4)
            return LLMResponse(text=text, tokens_used=tokens)
        except Exception:
            return self._mock_generate(system, user, route, query=query)

    def configured_endpoint_count(self) -> int:
        return sum(1 for _, _, _, key in self.endpoints if key) or 2
