"""检索结果类型"""

from dataclasses import dataclass


@dataclass
class RetrievalResult:
    chunk_id: str
    doc_id: str
    doc_title: str
    text: str
    page: int
    score: float
    excerpt: str
