# 智知库 ZhiZhiKB — 企业智能知识库 RAG 系统

海珠区 OPC 申报项目 · 零幻觉 · 强溯源 · 多租户 SaaS

## 架构

```mermaid
flowchart TB
    subgraph Client
        Admin[React Admin]
        Mobile[Uni-app H5]
    end
    subgraph Backend
        API[FastAPI]
        RAG[RAG Orchestrator]
        Router[Intent Router]
        Guard[Citation Guardrail]
    end
    subgraph Storage
        PG[(PostgreSQL)]
        Redis[(Redis)]
        MinIO[(MinIO)]
        Vec[InMemory / Milvus]
    end
    Admin --> API
    Mobile --> API
    API --> RAG
    RAG --> Router
    RAG --> Guard
    RAG --> Vec
    API --> PG
    API --> Redis
```

## 快速启动

```powershell
cd enterprise-rag-kb
copy .env.example .env
docker compose up -d

cd backend
pip install -e ".[dev]"
copy ..\.env.example .env
uvicorn app.main:app --reload --port 8000

# 新终端
cd frontend-admin
npm install
npm run dev
```

- 管理端: http://localhost:5173
- API 文档: http://localhost:8000/docs
- 默认账号: `admin@demo.com` / `admin123`

## 功能清单 F1–F13

| ID | 功能 | 状态 |
|----|------|------|
| F1 | 文档上传 PDF/DOCX/XLSX/TXT | ✅ |
| F2 | 解析→分块→向量化→入库 | ✅ |
| F3 | 混合检索 Dense+BM25→RRF→Rerank | ✅ |
| F4 | SSE 流式问答 + 溯源面板 | ✅ |
| F5 | 证据不足拒答 | ✅ |
| F6 | 多租户 + RBAC | ✅ |
| F7 | 审计日志 | ✅ |
| F8 | 👍/👎 → Bad Case JSONL | ✅ |
| F9 | medical/marketing/general 路由 | ✅ |
| F10 | Redis/内存多轮记忆 | ✅ |
| F11 | LiteLLM 四端点网关 | ✅ |
| F12 | Docker Compose | ✅ |
| F13 | 医疗/营销样例文档 | ✅ |

## 演示脚本

1. 登录管理端
2. 知识库 → 上传 `docs/sample/medical/faq.txt`
3. 问答 → 提问「阿司匹林剂量」→ 查看右侧溯源与医疗免责声明
4. 提问「2025年营收」→ 应拒答

## 政策申报材料映射

| 计划书条款 | 系统佐证 |
|------------|----------|
| 算力补贴 50% | LiteLLM 调用 + `tokens_used` 审计字段 |
| 数据补贴 30% | `docs/sample/` + `data/bad_cases/*.jsonl` |
| 零幻觉强溯源 | Citation Guardrail + SourcePanel |
| 医疗/营销场景 | Intent Router + 合规 Prompt |
| 一人公司轻量 | Docker Compose 单机部署 |

## 已知限制

- 开发模式默认 InMemory 向量库（`USE_INMEMORY_VECTOR=true`），生产切换 Milvus
- Embedding 使用轻量 hash 向量（dev）；生产可换 bge-m3
- Uni-app 移动端 H5 基础版，OCR/语音 Phase-2
- Mock LLM 默认开启（`USE_MOCK_LLM=true`），配置 API Key 后走 LiteLLM

## 测试

```powershell
cd backend
pytest tests -q
```

## 目录

```
backend/           FastAPI + RAG 管道
frontend-admin/    React 管理端
frontend-mobile/   Uni-app H5
docs/sample/       演示文档
infra/             Docker 与 SQL
```
