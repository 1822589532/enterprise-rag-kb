# 智知库 ZhiZhiKB — 企业智能知识库 RAG

> 海珠区 OPC 申报项目 · 零幻觉 · 强溯源 · 多租户 SaaS

## 给 Cursor Agent 的指令

**将以下文件作为唯一规格源，按 Loop 顺序自主构建，不向用户提问直到 BUILD COMPLETE：**

```
docs/AGENT_LOOP_PROMPT.md
```

在 Cursor Agent 模式中粘贴：

```
读取并严格执行 enterprise-rag-kb/docs/AGENT_LOOP_PROMPT.md。
从 LOOP-0 开始顺序执行至 LOOP-8，每 Loop 输出 Loop Report。
全部 F1–F13 验收通过后输出 BUILD COMPLETE，再询问我是否满意。
```

## 技术栈摘要

| 层 | 选型 |
|----|------|
| 后端 | FastAPI · LangGraph · LiteLLM · Celery |
| 检索 | Milvus Hybrid · BM25 · bge-reranker |
| 解析 | unstructured · PaddleOCR |
| 前端 | React + Vite + Ant Design |
| 移动 | Uni-app H5 |
| 基建 | PostgreSQL · Redis · MinIO · Docker Compose |

## 开源借鉴

- [RAGFlow](https://github.com/infiniflow/ragflow) — 文档理解、混合检索
- [superMEW](https://github.com/gioqnc/superMEW) — Agentic RAG、RBAC
- [LightRAG](https://github.com/HKUDS/LightRAG) — 知识图谱
- [LangGraph Milvus 教程](https://milvus.io/docs/agentic_rag_with_milvus_and_langgraph.md)

## 目录

```
backend/          # Python FastAPI
frontend-admin/   # React 管理端
frontend-mobile/  # Uni-app 移动端
docs/             # 规格与 API 文档
infra/            # Docker 与脚本
```

## 状态

- [ ] LOOP-0 ~ LOOP-8（见 AGENT_LOOP_PROMPT.md 验收清单 F1–F13）
