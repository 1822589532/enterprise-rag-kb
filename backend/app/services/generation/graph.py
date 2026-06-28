"""RAG 生成编排 — 检索 → 相关性过滤 → 精准抽取 → 生成"""

from collections.abc import AsyncGenerator
from dataclasses import dataclass, field

from app.core.config import settings
from app.services.generation.context_builder import (
    build_focused_context,
    filter_relevant_chunks,
    has_direct_answer,
)
from app.services.generation.guardrails import answer_supported_by_chunks, should_refuse
from app.services.llm.litellm_client import LLMClient
from app.services.retrieval.pipeline import RetrievalPipeline
from app.services.retrieval.types import RetrievalResult
from app.services.router.intent import classify_intent, get_route_prompt_suffix


@dataclass
class ChatState:
    tenant_id: str
    query: str
    route: str = "general"
    chunks: list[RetrievalResult] = field(default_factory=list)
    answer: str = ""
    refused: bool = False
    tokens_used: int = 0


SYSTEM_BASE = """你是企业知识库助手「智知库」。

【核心要求】
1. 必须直接回答用户的具体问题，不要介绍系统功能、不要泛泛而谈项目背景
2. 仅使用【参考资料】中与问题直接相关的句子作答
3. 涉及数字、比例、政策、名称时必须准确引用原文，不可改写或遗漏
4. 若参考资料中没有与问题直接相关的内容，仅回复：未在知识库中找到相关信息
5. 回答简洁、条理清晰，末尾标注引用编号如 [1][2]
6. 使用简体中文
"""


class RAGOrchestrator:
    def __init__(self):
        self.retrieval = RetrievalPipeline()
        self.llm = LLMClient()

    def _build_user_prompt(self, query: str, chunks: list[RetrievalResult]) -> str:
        focused_lines, src_indices = build_focused_context(query, chunks)

        parts = [
            "【参考资料 — 以下是与问题最相关的原文摘录】",
        ]
        for i, (line, src) in enumerate(zip(focused_lines, src_indices), 1):
            chunk = chunks[src - 1]
            parts.append(
                f"[{i}] 来源: {chunk.doc_title} 第{chunk.page}页\n{line}"
            )

        parts.append(f"\n【用户问题】\n{query}")
        parts.append(
            "\n【作答要求】请仅根据上述摘录直接回答问题。"
            "若摘录中有明确数字或政策条款，必须在回答中体现。"
            "不要回答与用户问题无关的内容。"
        )
        return "\n\n".join(parts)

    async def run(self, tenant_id: str, query: str) -> ChatState:
        state = ChatState(tenant_id=tenant_id, query=query)
        state.route = classify_intent(query)

        raw_chunks = self.retrieval.retrieve(tenant_id, query, top_n=8)
        state.chunks = filter_relevant_chunks(query, raw_chunks, min_score=0.15, max_chunks=4)

        if should_refuse(state.chunks) or not has_direct_answer(query, state.chunks):
            state.refused = True
            state.answer = settings.REFUSAL_MESSAGE
            state.chunks = []
            return state

        system = SYSTEM_BASE + get_route_prompt_suffix(state.route)
        user_prompt = self._build_user_prompt(query, state.chunks)
        resp = await self.llm.generate(system, user_prompt, route=state.route, query=query)

        if not answer_supported_by_chunks(resp.text, state.chunks):
            state.refused = True
            state.answer = settings.REFUSAL_MESSAGE
            state.chunks = []
        else:
            state.answer = resp.text
            state.tokens_used = resp.tokens_used

        return state

    async def stream(self, tenant_id: str, query: str) -> AsyncGenerator[dict, None]:
        state = await self.run(tenant_id, query)

        for chunk in state.chunks:
            yield {
                "type": "source",
                "data": {
                    "doc_id": chunk.doc_id,
                    "chunk_id": chunk.chunk_id,
                    "doc_title": chunk.doc_title,
                    "page": chunk.page,
                    "score": chunk.score,
                    "excerpt": chunk.excerpt,
                },
            }

        if state.refused:
            yield {"type": "refusal", "data": {"message": state.answer}}
        else:
            for i in range(0, len(state.answer), 8):
                yield {"type": "token", "data": state.answer[i : i + 8]}

        yield {
            "type": "done",
            "data": {
                "answer": state.answer,
                "sources": [
                    {
                        "doc_id": c.doc_id,
                        "chunk_id": c.chunk_id,
                        "doc_title": c.doc_title,
                        "page": c.page,
                        "score": c.score,
                        "excerpt": c.excerpt,
                    }
                    for c in state.chunks
                ],
                "route": state.route,
                "refused": state.refused,
                "tokens_used": state.tokens_used,
            },
        }
