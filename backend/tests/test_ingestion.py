"""文档解析与分块测试"""

from app.services.ingestion.chunker import chunk_blocks
from app.services.ingestion.parser import ParsedBlock, parse_document, parse_txt


def test_parse_txt():
    blocks = parse_txt("产品A价格100元。适用于企业知识库场景。".encode())
    assert len(blocks) == 1
    assert "100元" in blocks[0].text


def test_chunk_blocks():
    blocks = [ParsedBlock(text="这是一段测试文本。" * 100, page=1)]
    chunks = chunk_blocks(blocks, chunk_size=50, overlap=10)
    assert len(chunks) > 1
    assert chunks[0].level == "L1"


def test_parse_document_txt():
    data = "医疗FAQ：阿司匹林常用剂量需遵医嘱。".encode("utf-8")
    blocks = parse_document(data, "faq.txt", "text/plain")
    assert blocks[0].text
