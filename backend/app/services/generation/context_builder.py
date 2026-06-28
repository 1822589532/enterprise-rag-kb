"""从检索块中提取与问题最相关的句子，避免答非所问"""

import re

from app.services.retrieval.reranker import _keyword_overlap
from app.services.retrieval.types import RetrievalResult


def _split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[。！？；\n])", text)
    return [p.strip() for p in parts if len(p.strip()) >= 6]


def _query_keywords(query: str) -> list[str]:
    """提取查询中的有效关键词（含 2+ 字中文词）"""
    q = query.strip()
    # 去掉句末问法，避免整句被当成一个关键词
    q = re.sub(
        r"(是多少|有多少|有哪些|有什么|怎么样|如何|怎么|什么样|请问|多少|吗|呢)[？?。!！]*$",
        "",
        q,
    )
    q = re.sub(r"[？?。!！]+$", "", q)

    words = re.findall(r"[\u4e00-\u9fff]{2,}|[A-Za-z0-9]+(?:\.\d+)?%?", q)
    stop = {"什么", "怎么", "如何", "哪些", "有没有", "是什么", "什么样", "请问", "多少"}
    keywords = [w for w in words if w not in stop]

    # 长中文串拆成 2~4 字片段，便于命中「海珠区」「算力补贴」等
    expanded: list[str] = []
    for w in keywords:
        expanded.append(w)
        if len(w) > 4:
            for length in (2, 3, 4):
                for i in range(len(w) - length + 1):
                    sub = w[i : i + length]
                    if sub not in stop:
                        expanded.append(sub)

    return list(dict.fromkeys(expanded))


def score_sentence(query: str, sentence: str) -> float:
    kw_score = _keyword_overlap(query, sentence)
    keywords = _query_keywords(query)
    if not keywords:
        return kw_score
    hit = sum(1 for k in keywords if k in sentence)
    phrase_bonus = hit / len(keywords) * 0.5
    # 含数字/百分比的句子对政策类问题加分
    if re.search(r"\d", query) or any(w in query for w in ("多少", "比例", "补贴", "上限")):
        if re.search(r"\d+(?:\.\d+)?%?", sentence):
            phrase_bonus += 0.25
    return min(1.0, kw_score * 0.5 + phrase_bonus)


def filter_relevant_chunks(
    query: str,
    chunks: list[RetrievalResult],
    min_score: float = 0.2,
    max_chunks: int = 3,
) -> list[RetrievalResult]:
    """过滤与问题弱相关的 chunk，优先保留标题/正文命中关键词的段落"""
    keywords = _query_keywords(query)
    scored: list[tuple[float, RetrievalResult]] = []

    for chunk in chunks:
        text_score = _keyword_overlap(query, chunk.text)
        title_score = sum(0.15 for k in keywords if k in (chunk.doc_title or ""))
        best_sent = max((score_sentence(query, s) for s in _split_sentences(chunk.text)), default=0.0)
        final = 0.4 * text_score + 0.3 * best_sent + title_score
        if final >= min_score:
            scored.append((final, chunk))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for _, c in scored[:max_chunks]]


def build_focused_context(
    query: str,
    chunks: list[RetrievalResult],
    max_sentences: int = 8,
) -> tuple[list[str], list[int]]:
    """
    从各 chunk 抽取与问题最相关的句子。
    返回 (focused_lines, source_indices) — source_indices 对应引用编号。
    """
    keywords = _query_keywords(query)
    if not keywords:
        keywords = [query[:20]]

    candidates: list[tuple[float, int, str]] = []

    for idx, chunk in enumerate(chunks):
        for sent in _split_sentences(chunk.text):
            s = score_sentence(query, sent)
            kw_hit = any(k in sent for k in keywords)
            overlap_hit = _keyword_overlap(query, sent) >= 0.15
            if (kw_hit or overlap_hit) and s >= 0.12:
                candidates.append((s, idx + 1, sent))

    candidates.sort(key=lambda x: x[0], reverse=True)

    if not candidates:
        # 降级：取每个 chunk 前 2 句
        lines: list[str] = []
        indices: list[int] = []
        for idx, chunk in enumerate(chunks[:2]):
            sents = _split_sentences(chunk.text)[:2]
            for s in sents:
                lines.append(s)
                indices.append(idx + 1)
        return lines, indices

    seen: set[str] = set()
    lines: list[str] = []
    indices: list[int] = []
    for _, src_idx, sent in candidates:
        if sent in seen:
            continue
        seen.add(sent)
        lines.append(sent)
        indices.append(src_idx)
        if len(lines) >= max_sentences:
            break

    return lines, indices


def has_direct_answer(query: str, chunks: list[RetrievalResult]) -> bool:
    """判断参考资料中是否存在与问题直接相关的句子"""
    lines, _ = build_focused_context(query, chunks, max_sentences=3)
    if not lines:
        return False
    return any(score_sentence(query, line) >= 0.2 for line in lines)
