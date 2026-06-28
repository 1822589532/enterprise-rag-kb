"""文档分块 — L1 段落级"""

from dataclasses import dataclass

from app.services.ingestion.parser import ParsedBlock


@dataclass
class TextChunk:
    text: str
    page: int
    level: str = "L1"
    chunk_index: int = 0
    token_count: int = 0


def _estimate_tokens(text: str) -> int:
    return max(1, len(text) // 2)


def chunk_blocks(
    blocks: list[ParsedBlock],
    chunk_size: int = 512,
    overlap: int = 64,
) -> list[TextChunk]:
    """按字符近似 token 切分（MVP：512 字符块，64 重叠）"""
    char_size = chunk_size * 2
    char_overlap = overlap * 2
    chunks: list[TextChunk] = []
    idx = 0

    for block in blocks:
        text = block.text
        start = 0
        while start < len(text):
            end = min(start + char_size, len(text))
            piece = text[start:end].strip()
            if piece:
                chunks.append(
                    TextChunk(
                        text=piece,
                        page=block.page,
                        level="L1",
                        chunk_index=idx,
                        token_count=_estimate_tokens(piece),
                    )
                )
                idx += 1
            if end >= len(text):
                break
            start = end - char_overlap

    return chunks
