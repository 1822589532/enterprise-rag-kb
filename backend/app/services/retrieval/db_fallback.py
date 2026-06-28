"""DB 检索回退 — 当内存向量库无结果时从 SQLite 读取 chunk"""

import re
import sqlite3
from pathlib import Path

from app.core.config import settings
from app.services.retrieval.types import RetrievalResult


def _db_path() -> Path | None:
    url = settings.DATABASE_URL
    if "sqlite" not in url:
        return None
    # sqlite+aiosqlite:///./zhizhikb.db
    part = url.split("///")[-1]
    p = Path(part)
    if p.exists():
        return p
    return Path("zhizhikb.db") if Path("zhizhikb.db").exists() else None


def _score(query: str, text: str) -> float:
    from app.services.retrieval.reranker import _keyword_overlap
    from app.services.generation.context_builder import score_sentence, _split_sentences

    overlap = _keyword_overlap(query, text)
    best_sent = max((score_sentence(query, s) for s in _split_sentences(text)), default=0.0)
    return 0.5 * overlap + 0.5 * best_sent


def retrieve_from_db(tenant_id: str, query: str, top_n: int = 5) -> list[RetrievalResult]:
    db = _db_path()
    if not db:
        return []

    conn = sqlite3.connect(str(db))
    try:
        rows = conn.execute(
            """
            SELECT c.id, c.document_id, c.text, c.page, d.filename
            FROM chunks c
            JOIN documents d ON c.document_id = d.id
            WHERE c.tenant_id = ? AND d.is_deleted = 0
            """,
            (tenant_id,),
        ).fetchall()
    finally:
        conn.close()

    scored: list[tuple[float, RetrievalResult]] = []
    for chunk_id, doc_id, text, page, filename in rows:
        score = _score(query, text)
        if score > 0:
            scored.append(
                (
                    score,
                    RetrievalResult(
                        chunk_id=str(chunk_id),
                        doc_id=str(doc_id),
                        doc_title=filename or "",
                        text=text,
                        page=page or 1,
                        score=score,
                        excerpt=text[:200],
                    ),
                )
            )
    scored.sort(key=lambda x: x[0], reverse=True)
    return [r for _, r in scored[:top_n]]
