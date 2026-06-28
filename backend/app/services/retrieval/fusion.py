"""RRF 融合排序"""

from app.services.ingestion.indexer import VectorRecord


def reciprocal_rank_fusion(
    result_lists: list[list[tuple[VectorRecord, float]]],
    k: int = 60,
) -> list[tuple[VectorRecord, float]]:
    scores: dict[str, float] = {}
    records: dict[str, VectorRecord] = {}

    for results in result_lists:
        for rank, (record, _) in enumerate(results, start=1):
            scores[record.chunk_id] = scores.get(record.chunk_id, 0.0) + 1.0 / (k + rank)
            records[record.chunk_id] = record

    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [(records[cid], score) for cid, score in ranked]
