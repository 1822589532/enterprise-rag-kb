"""混合检索测试"""

import uuid

from app.services.ingestion.indexer import Indexer, VectorRecord, get_vector_store
from app.services.retrieval.fusion import reciprocal_rank_fusion
from app.services.retrieval.pipeline import RetrievalPipeline


def test_rrf_fusion():
    r1 = VectorRecord("c1", "t1", "d1", "doc", "hello world", 1, [0.1])
    r2 = VectorRecord("c2", "t1", "d1", "doc", "foo bar", 1, [0.2])
    fused = reciprocal_rank_fusion([[ (r1, 0.9), (r2, 0.5) ], [ (r2, 0.8), (r1, 0.4) ]])
    assert len(fused) == 2
    assert fused[0][0].chunk_id in ("c1", "c2")


def test_hybrid_retrieval_keyword_hit():
    tenant = str(uuid.uuid4())
    store = get_vector_store()
    store.upsert([
        VectorRecord("c1", tenant, "d1", "产品手册", "产品A价格100元，企业版年费1200元。", 1, [0.0]*384),
        VectorRecord("c2", tenant, "d1", "产品手册", "无关内容关于天气预报。", 2, [0.0]*384),
    ])
    from app.services.ingestion.embedder import _hash_embed
    store._records[0].embedding = _hash_embed("产品A价格100元", 384)
    store._records[1].embedding = _hash_embed("天气预报", 384)

    pipeline = RetrievalPipeline(score_threshold=0.01)
    results = pipeline.retrieve(tenant, "产品A价格")
    assert results
    assert any("100元" in r.text for r in results)
