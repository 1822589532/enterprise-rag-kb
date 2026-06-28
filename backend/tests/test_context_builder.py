"""精准抽取与答非所问回归测试"""

from app.services.generation.context_builder import (
    build_focused_context,
    filter_relevant_chunks,
    has_direct_answer,
)
from app.services.retrieval.types import RetrievalResult


SAMPLE_TEXT = """
一、项目背景与建设目标
本项目旨在利用海珠区AI产业生态优势，依托OpenClaw、阿里CoPaw、网易Lobster AI、广州数科Cclawd等四大底层AI算力与大模型平台，打造零幻觉、强溯源、低门槛的智能知识库问答系统。

项目与政策结合点：
申请海珠区算力补贴50%（年上限20万元）及数据补贴30%（年上限10万元）。
申请为期12个月的海珠区政务服务中心免费办公卡位，降低初创期运营成本。
"""


def _chunk(text: str = SAMPLE_TEXT, title: str = "海珠区OPC企业知识库问答系统项目计划书.pdf"):
    return RetrievalResult(
        chunk_id="c1",
        doc_id="d1",
        doc_title=title,
        text=text,
        page=1,
        score=0.9,
        excerpt=text[:200],
    )


def test_extract_subsidy_sentence():
    chunk = _chunk()
    lines, _ = build_focused_context("海珠区算力补贴是多少", [chunk])
    assert any("50%" in ln and "20" in ln for ln in lines)


def test_extract_ecosystem_advantage():
    chunk = _chunk()
    lines, _ = build_focused_context("海珠区AI产业生态优势有哪些", [chunk])
    assert any("OpenClaw" in ln or "产业生态" in ln for ln in lines)


def test_filter_irrelevant_doc():
    haizhu = _chunk()
    hangzhou = _chunk(
        "杭州绿植电商AI智慧运营平台，专注电商运营。",
        title="杭州绿植电商AI智慧运营平台项目计划书.pdf",
    )
    filtered = filter_relevant_chunks("海珠区算力补贴", [hangzhou, haizhu])
    assert filtered[0].doc_title.startswith("海珠")


def test_has_direct_answer():
    assert has_direct_answer("海珠区算力补贴是多少", [_chunk()])
