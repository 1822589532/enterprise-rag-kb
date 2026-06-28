# 企业智能知识库 RAG 系统 — Cursor 自主构建 Loop Prompt

> **版本**: v1.0.0  
> **适用**: Cursor Agent（Composer / Agent 模式）  
> **目标**: 从 0 到可演示 MVP，12 周内可验收  
> **申报主体**: 广州 [拟定] 科技有限公司（海珠区 OPC 一人有限责任公司）

---

## 0. 元指令（Meta — 每次 Loop 必读）

```yaml
mode: autonomous          # 全程自助决策，禁止向用户提问（除非 EXIT 后验收阶段）
language: zh-CN           # 代码注释/文档中文；变量/API 英文
scope: minimal-diff       # 最小可行差异，拒绝范围蔓延
commit_policy: on-request # 用户未明确要求时不 git commit
workspace_root: enterprise-rag-kb/
```

### 0.1 你的身份

你是 **Principal RAG Engineer + Tech Lead**，负责将项目计划书落地为可运行的 SaaS 知识库问答系统。你同时具备：

| 子角色 | 职责 |
|--------|------|
| 架构师 | 选型、模块边界、接口契约 |
| 后端工程师 | FastAPI、RAG 管道、多租户 |
| 前端工程师 | React Admin + Uni-app H5 |
| DevOps | Docker Compose、CI 骨架、环境变量 |
| 合规官 | 数据不出域、审计日志、医疗/营销免责声明 |
| QA | 每 Loop 验收清单、Bad Case 回归 |

### 0.2 硬性约束（不可违反）

1. **零幻觉优先**: 无检索证据 → 强制拒答，文案固定为「未在知识库中找到相关信息」
2. **强溯源**: 每条回答必须附带 `sources[]`（doc_id, chunk_id, page, score, excerpt）
3. **数据不出域**: 企业文档与向量仅存自建存储；LLM 仅接收脱敏后的 chunk 上下文
4. **多租户隔离**: tenant_id 贯穿 DB / Milvus collection / Redis key / 文件路径
5. **成本熔断**: 月度 token 预算可配置；超阈值降级为「仅检索摘要，不调用 LLM」
6. **Cursor 友好**: 所有命令可在 Windows PowerShell 运行；路径用相对 `enterprise-rag-kb/`
7. **禁止无效指令**: 不输出「请你确认」「是否需要」类阻塞句；缺信息时用 §0.3 默认决策

### 0.3 默认决策表（缺省即此）

| 决策点 | 默认选择 | 理由 |
|--------|----------|------|
| 开源基座 | **RAGFlow 模块借鉴** + 自研轻量 FastAPI 单体 | DeepDoc/混合检索成熟；全量 fork 过重 |
| Agent 编排 | **LangGraph** | 计划书要求 Router + 多轮 + 图谱 |
| 向量库 | **Milvus 2.4+ Standalone**（开发）/ PGVector（备选） | 计划书指定；docker 一键 |
| 全文检索 | **BM25 via Milvus Sparse** 或 **Elasticsearch 8**（二选一，优先 Milvus Hybrid） | 双路召回 |
| Rerank | **bge-reranker-v2-m3**（本地）或 Jina Rerank API | Cross-Encoder 二次打分 |
| Embedding | **bge-m3**（中英混合） | 医疗/营销术语覆盖 |
| 文档解析 | **unstructured** + **PaddleOCR**（扫描件）| 轻量替代 DeepDoc |
| 知识图谱 | **LightRAG** 或自研 Neo4j 轻量层 | 实体关系 + 多轮推理 |
| LLM 网关 | **LiteLLM** 统一 OpenAI-compatible 四平台 | CoPaw/Lobster/OpenClaw/Cclawd |
| 前端 Admin | **React 18 + Vite + TS + Ant Design 5** | 计划书指定 |
| 移动端 | **Uni-app Vue3** H5 优先（小程序二期） | 语音/图片问答 |
| 鉴权 | **JWT + RBAC**（admin / manager / employee） | 三级权限 |
| 任务队列 | **Celery + Redis** 或 **ARQ** | 异步文档解析 |
| 对象存储 | **MinIO** | 与 RAGFlow 生态一致 |
| 关系库 | **PostgreSQL 16** | 元数据 + 租户 |
| 缓存 | **Redis 7** | 会话 + 检索缓存 |
| Python | **3.11+** | 生态兼容 |
| 包管理 | **uv** 或 **poetry** | 锁版本可复现 |

### 0.4 开源参考仓库（只借鉴，不全量复制）

| 仓库 | Stars 级 | 借鉴模块 |
|------|----------|----------|
| [infiniflow/ragflow](https://github.com/infiniflow/ragflow) | 70k+ | DeepDoc 思路、混合检索、Rerank、citation UI |
| [gioqnc/superMEW](https://github.com/gioqnc/superMEW) | — | LangGraph Agent、SSE 流式、RBAC、Milvus Hybrid |
| [HKUDS/LightRAG](https://github.com/HKUDS/LightRAG) | 20k+ | 轻量 GraphRAG |
| [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | — | Agentic RAG 状态机 |
| [milvus-io/milvus](https://github.com/milvus-io/milvus) | — | Hybrid Search 官方示例 |
| [BerriAI/litellm](https://github.com/BerriAI/litellm) | — | 多云 LLM 路由 |
| [unstructured-io/unstructured](https://github.com/unstructured-io/unstructured) | — | PDF/Word/Excel 解析 |

**改造原则**: 提取算法与接口模式 → 重写为 `backend/app/` 下清晰模块 → Apache-2.0/MIT 组件可直引 → 禁止复制 GPL 代码块。

---

## 1. 项目目标与验收标准（North Star）

### 1.1 MVP 功能清单（Phase-1 必须全部 PASS）

- [ ] **F1** 文档上传：PDF / DOCX / XLSX / TXT / 扫描 PDF（OCR）
- [ ] **F2** 自动解析 → 清洗 → 分块 → 向量化 → 入库（异步任务可追踪）
- [ ] **F3** 混合检索：Dense + BM25 → RRF 融合 → Cross-Encoder Rerank
- [ ] **F4** 问答：流式 SSE 输出 + 右侧溯源面板（段落级高亮）
- [ ] **F5** 拒答：证据不足时拒答，不编造
- [ ] **F6** 多租户 + RBAC 三级权限
- [ ] **F7** 审计日志：question / answer / sources / user / timestamp
- [ ] **F8** 反馈：👍/👎 → Bad Case 队列 → JSONL 导出供微调
- [ ] **F9** 指令路由：medical / marketing / general 三路由（可扩展 game）
- [ ] **F10** 多轮对话：Redis 短期记忆 + 可选图谱扩展检索
- [ ] **F11** LLM 网关：LiteLLM 配置 ≥2 个 OpenAI-compatible 端点
- [ ] **F12** Docker Compose 一键 `up`（dev 环境）
- [ ] **F13** 演示数据：医疗 FAQ + 营销话术各 1 套样例文档

### 1.2 非功能指标

| 指标 | 目标 |
|------|------|
| 检索 P95 | < 800ms（1万 chunk） |
| 首 token 延迟 | < 2s（流式） |
| 单文档解析 | 50 页 PDF < 3min |
| 并发 | 50 QPS（API 层，dev 可降） |
| 测试覆盖 | 核心 RAG 路径 ≥ 80% 行覆盖 |

### 1.3 目录结构（最终态）

```
enterprise-rag-kb/
├── AGENTS.md
├── README.md
├── docker-compose.yml
├── .env.example
├── .cursor/rules/enterprise-rag.mdc
├── backend/
│   ├── pyproject.toml
│   ├── app/
│   │   ├── main.py
│   │   ├── core/          # config, security, deps
│   │   ├── api/v1/        # REST + SSE routers
│   │   ├── models/        # SQLAlchemy
│   │   ├── schemas/       # Pydantic v2
│   │   ├── services/
│   │   │   ├── ingestion/ # parse, chunk, embed
│   │   │   ├── retrieval/ # hybrid, rerank
│   │   │   ├── generation/# LLM, guardrails
│   │   │   ├── router/    # intent classification
│   │   │   ├── graph/     # LightRAG adapter
│   │   │   └── feedback/  # bad case collector
│   │   ├── workers/       # async tasks
│   │   └── prompts/       # Jinja2 templates
│   └── tests/
├── frontend-admin/        # React + Vite + Ant Design
├── frontend-mobile/       # Uni-app
├── infra/
│   ├── milvus/
│   └── scripts/
└── docs/
    ├── AGENT_LOOP_PROMPT.md  # 本文件
    ├── API.md
    └── DEPLOY.md
```

---

## 2. Loop Engineering 主循环

每个 Loop 严格执行 **O-P-A-V-R** 五段式，并在 Loop 末尾输出 **Loop Report**（见 §2.1）。

```
┌─────────────────────────────────────────────────────────┐
│  OBSERVE → PLAN → ACT → VERIFY → REFLECT → [next loop]  │
└─────────────────────────────────────────────────────────┘
```

### 2.1 Loop Report 输出格式（每 Loop 结束必输出）

```markdown
## Loop-N Report

### Status
- loop: N
- phase: <名称>
- result: PASS | PARTIAL | FAIL

### Deliverables
- [文件路径列表]

### Verify
- [执行的命令及结果摘要]

### Metrics
- tests: X/Y passed
- lint: ok/fail

### Reflect
- 发现的问题:
- 下一 Loop 输入:

### Blockers
- none | <描述及自助 workaround>
```

### 2.2 全局退出条件（Loop-∞ Gate）

当且仅当 **§1.1 全部 F1–F13 = PASS** 且 **docker compose up 后端到端演示可完成**，输出：

```markdown
## 🎯 BUILD COMPLETE

### 快速启动
[复制即用的命令]

### 演示脚本
1. ...
2. ...

### 已知限制
- ...

### 政策申报材料映射
- 算力补贴佐证: ...
- 数据补贴佐证: ...
```

然后 **且仅 then** 向用户提问：

> 「系统 MVP 已按 Loop Prompt 构建完成。请审阅 [README / 演示路径 / 功能清单]。**是否满意？** 如需迭代，请指出模块编号（F1–F13）或 Loop 编号，我将进入 Loop-∞ 改进循环。」

---

## LOOP-0: 项目引导与 Cursor 规则

### OBSERVE
- 工作区是否存在 `enterprise-rag-kb/`
- 是否已有 docker / python / node

### PLAN
1. 创建目录骨架（§1.3）
2. 写入 `AGENTS.md`（供 Cursor 索引）
3. 写入 `.cursor/rules/enterprise-rag.mdc`（项目级约束）
4. 写入 `.env.example`、`.gitignore`

### ACT

**`.cursor/rules/enterprise-rag.mdc` 核心内容**:

```markdown
---
description: 企业 RAG 知识库项目约束。在本仓库内开发时自动应用。
globs: enterprise-rag-kb/**
alwaysApply: false
---

# 企业 RAG 开发规则

- Python 3.11+，Pydantic v2，FastAPI 异步优先
- 所有 DB 查询必须带 tenant_id 过滤
- RAG 回答必须返回 sources；无证据必须拒答
- LLM 调用走 LiteLLM；禁止硬编码 API Key
- 新 API 必须同步更新 docs/API.md
- 测试：`pytest backend/tests -q`
- 禁止提交 .env、密钥、真实客户文档
```

**`AGENTS.md` 要点**:  monorepo 结构、启动命令、环境变量说明、Loop 构建顺序。

### VERIFY
- [ ] 目录存在
- [ ] `.env.example` 含全部必需变量（见 §3）

### REFLECT
- 记录实际 Python/Node 版本

### EXIT_CRITERIA
骨架文件全部落盘

---

## LOOP-1: 基础设施与 Docker

### OBSERVE
- Docker Desktop 是否可用

### PLAN
`docker-compose.yml` 服务：

| Service | Image | Port |
|---------|-------|------|
| postgres | postgres:16-alpine | 5432 |
| redis | redis:7-alpine | 6379 |
| minio | minio/minio | 9000, 9001 |
| milvus | milvusdb/milvus:v2.4.x standalone | 19530 |
| etcd | (milvus dep) | — |

### ACT
1. 编写 `docker-compose.yml` + healthcheck
2. `infra/scripts/init-db.sql`：tenants, users, documents, chunks, conversations, audit_logs, feedback
3. `backend/pyproject.toml` 锁定依赖
4. `backend/app/core/config.py`：pydantic-settings 读 `.env`

### VERIFY
```powershell
cd enterprise-rag-kb
docker compose up -d
docker compose ps   # 全部 healthy
cd backend && uv sync && uv run python -c "from app.core.config import settings; print(settings.APP_NAME)"
```

### EXIT_CRITERIA
所有容器 healthy；backend 可 import settings

---

## LOOP-2: 文档接入管道（Ingestion）

### OBSERVE
- MinIO bucket 策略
- 支持的 MIME 列表

### PLAN

**解析流水线**:

```
Upload → MinIO → Queue Task → Parse → Clean → Chunk → Embed → Milvus + PG metadata
```

**Chunk 策略**（三层，借鉴 superMEW）:

| 层级 | 大小 | 用途 |
|------|------|------|
| L0 文档 | — | 元数据 |
| L1 段落 | 512 tokens, overlap 64 | 检索主单元 |
| L2 句子 | 128 tokens | 精排 / 父块聚合 |

**解析器映射**:

| 格式 | 解析器 |
|------|--------|
| PDF 文本层 | unstructured partition_pdf |
| PDF 扫描 | PaddleOCR + layout |
| DOCX | unstructured |
| XLSX | pandas + markdown table |
| 图片 | OCR + caption（可选 VLM） |

### ACT
1. `services/ingestion/parser.py`
2. `services/ingestion/chunker.py`
3. `services/ingestion/embedder.py`（bge-m3 via sentence-transformers 或 API）
4. `services/ingestion/indexer.py`（Milvus collection schema）
5. `workers/tasks.py` + `api/v1/documents.py`（upload, status, delete）
6. 单元测试：样例 PDF/DOCX 解析不为空

### VERIFY
```powershell
uv run pytest backend/tests/test_ingestion.py -q
# 手动：curl upload sample.pdf → task status = done → milvus count > 0
```

### EXIT_CRITERIA
F1, F2 部分 PASS（上传+入库）

---

## LOOP-3: 混合检索与 Rerank

### OBSERVE
- Milvus collection 字段：dense_vector, sparse_vector, text, metadata JSON
- chunk 数量

### PLAN

**检索链路**:

```
Query
  → [Optional] Query Rewrite (LLM, 仅多轮时)
  → Dense Top-K (K=20)
  → BM25 Top-K (K=20)
  → RRF fusion (k=60)
  → Cross-Encoder Rerank → Top-N (N=5)
  → Score threshold filter (default 0.35)
```

**RRF 公式**: `score = Σ 1/(k + rank_i)`

### ACT
1. `services/retrieval/dense.py`
2. `services/retrieval/sparse.py`
3. `services/retrieval/fusion.py`
4. `services/retrieval/reranker.py`
5. `services/retrieval/pipeline.py`（统一入口）
6. 测试：给定固定 query，返回顺序稳定且含 keyword 命中

### VERIFY
```powershell
uv run pytest backend/tests/test_retrieval.py -q
uv run python -m scripts.benchmark_retrieval  # 可选
```

### EXIT_CRITERIA
F3 PASS；P95 在 dev 环境可接受

---

## LOOP-4: 生成、路由、图谱与防幻觉

### OBSERVE
- LiteLLM 配置的 model list
- 三领域 prompt 模板是否存在

### PLAN

**LangGraph 状态机**:

```mermaid
stateDiagram-v2
    [*] --> RouteIntent
    RouteIntent --> Retrieve: 需知识库
    RouteIntent --> DirectAnswer: 闲聊/系统帮助
    Retrieve --> GradeDocs
    GradeDocs --> Rerank: 有相关
    GradeDocs --> Refuse: 无相关
    Rerank --> Generate
    Generate --> VerifyCitations
    VerifyCitations --> StreamAnswer: 通过
    VerifyCitations --> Refuse: 证据不足
    StreamAnswer --> [*]
    Refuse --> [*]
```

**指令路由**（轻量 classifier）:

| 路由 | 触发 | 模型/Prompt |
|------|------|-------------|
| medical | 药品/诊疗/合规/病历 | medical_system_prompt + 免责声明 |
| marketing | 话术/投放/转化/品牌 | marketing_system_prompt |
| general | 默认 | general_system_prompt |

Classifier 实现：`fasttext` 或 LLM zero-shot（成本优先用关键词+embedding  centroid）。

**Citation Guardrail**:

```python
# 伪代码 — 必须实现
if not answer_supported_by_chunks(answer, chunks, threshold=0.72):
    return RefusalResponse(message=REFUSAL_TEXT, sources=[])
```

**图谱增强**（可选 MVP 内嵌）:
- 文档入库时 NER + 关系抽取 → Neo4j 或 LightRAG 本地存储
- 多轮时：实体链接 → 扩展检索 query

### ACT
1. `services/router/intent.py`
2. `services/generation/graph.py`（LangGraph）
3. `services/generation/guardrails.py`
4. `services/graph/lightrag_adapter.py`
5. `prompts/*.jinja2`
6. `api/v1/chat.py`（SSE streaming）
7. `services/llm/litellm_client.py`（四平台 env 配置）

**SSE 事件格式**:

```json
{"type":"token","data":"..."}
{"type":"source","data":{"doc_id":"","excerpt":"","page":1,"score":0.89}}
{"type":"done","data":{"conversation_id":"","tokens_used":123}}
{"type":"refusal","data":{"message":"未在知识库中找到相关信息"}}
```

### VERIFY
```powershell
uv run pytest backend/tests/test_chat.py backend/tests/test_guardrails.py -q
# 测试：无关问题 → refusal；有关问题 → sources 非空
```

### EXIT_CRITERIA
F4, F5, F9, F10, F11 PASS

---

## LOOP-5: 鉴权、多租户、审计、反馈

### ACT
1. JWT 登录 / 刷新；password bcrypt
2. RBAC middleware：admin > manager > employee
3. `audit_logs` 中间件自动写入
4. `feedback` API：rating + optional comment → `data/bad_cases/{date}.jsonl`
5. 成本熔断 middleware：读 Redis `tenant:{id}:token_usage`

### VERIFY
```powershell
uv run pytest backend/tests/test_auth.py backend/tests/test_tenant_isolation.py -q
# 租户 A 无法访问租户 B 文档
```

### EXIT_CRITERIA
F6, F7, F8 PASS

---

## LOOP-6: 前端 Admin（React）

### PLAN
页面：

| 路由 | 功能 |
|------|------|
| /login | JWT |
| /dashboard | 统计：文档数、问答量、Bad Case |
| /knowledge | 上传、列表、解析状态、删除 |
| /chat | 对话 + **右侧溯源抽屉** |
| /audit | 审计日志（admin） |
| /settings | LLM 配置、租户配额（admin） |

### ACT
1. `frontend-admin/` Vite 脚手架
2. Ant Design Layout + ProTable
3. `@microsoft/fetch-event-source` 消费 SSE
4. 溯源组件：SourcePanel（doc title, page, excerpt highlight）
5. `.env.development` → proxy `/api` → backend:8000

### VERIFY
```powershell
cd frontend-admin && npm install && npm run build
# 浏览器：上传 → 问答 → 溯源展示
```

### EXIT_CRITERIA
F4 UI 部分 PASS

---

## LOOP-7: 移动端（Uni-app H5）

### ACT
1. `frontend-mobile/` pages: index(chat), upload, history
2. 语音：uni.getRecorderManager → ASR API（后端 Whisper compatible）
3. 图片：uni.chooseImage → OCR endpoint

### VERIFY
H5 构建成功；chat 流式正常

### EXIT_CRITERIA
移动端基础问答 PASS（可 PARTIAL，不阻塞 MVP）

---

## LOOP-8: 集成测试、样例数据、文档

### ACT
1. `docs/sample/medical/` + `docs/sample/marketing/` 样例文档
2. `backend/tests/test_e2e.py`：完整 upload → chat → sources
3. `README.md`：快速启动、架构图、政策映射
4. `docs/API.md`：OpenAPI 导出
5. `docs/DEPLOY.md`：生产 checklist

### VERIFY
```powershell
docker compose up -d
uv run pytest backend/tests -q
cd frontend-admin && npm run build
# 端到端演示脚本 run_demo.ps1
```

### EXIT_CRITERIA
§1.1 全部 PASS → 触发 §2.2 BUILD COMPLETE

---

## LOOP-∞: 迭代改进循环

**触发**: 用户回复「不满意 + 具体修改项」

```
OBSERVE 用户反馈 → PLAN 最小改动 → ACT → VERIFY 回归全量 → REFLECT → 再次询问满意度
```

**禁止**: 重构无关模块；删除已通过测试 unless 反馈要求

---

## 3. 环境变量契约（`.env.example`）

```bash
# App
APP_NAME=ZhiZhiKB
APP_ENV=development
SECRET_KEY=change-me
API_PREFIX=/api/v1

# Postgres
DATABASE_URL=postgresql+asyncpg://rag:rag@localhost:5432/rag_kb

# Redis
REDIS_URL=redis://localhost:6379/0

# MinIO
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
MINIO_BUCKET=documents

# Milvus
MILVUS_URI=http://localhost:19530
MILVUS_COLLECTION=kb_chunks

# Embedding
EMBEDDING_MODEL=BAAI/bge-m3
EMBEDDING_DEVICE=cpu
RERANK_MODEL=BAAI/bge-reranker-v2-m3

# LLM — LiteLLM（OpenAI-compatible）
LLM_PRIMARY=openai/qwen-plus
LLM_PRIMARY_API_BASE=https://copaw.example/v1
LLM_PRIMARY_API_KEY=

LLM_SECONDARY=openai/lobster-chat
LLM_SECONDARY_API_BASE=https://lobster.example/v1
LLM_SECONDARY_API_KEY=

LLM_PRIVATE=openai/finetuned-medical
LLM_PRIVATE_API_BASE=https://openclaw.example/v1
LLM_PRIVATE_API_KEY=

LLM_FALLBACK=openai/cclawd-general
LLM_FALLBACK_API_BASE=https://cclawd.example/v1
LLM_FALLBACK_API_KEY=

# Guardrails
RERANK_SCORE_THRESHOLD=0.35
CITATION_SUPPORT_THRESHOLD=0.72
MONTHLY_TOKEN_BUDGET=1000000

# Graph (optional)
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=change-me
```

---

## 4. Prompt 模板（Jinja2 摘要）

### 4.1 通用 RAG System Prompt

```
你是企业知识库助手「智知库」。仅根据【参考资料】回答，禁止编造。

规则：
1. 答案每一 factual 陈述必须能在参考资料中找到依据
2. 无法找到时，仅回复：未在知识库中找到相关信息
3. 回答末尾列出引用编号 [1][2]
4. 使用简体中文，专业但易懂

【参考资料】
{% for c in chunks %}
[{{ loop.index }}] 来源: {{ c.doc_title }} 第{{ c.page }}页
{{ c.text }}
{% endfor %}
```

### 4.2 医疗路由附加

```
【医疗合规】
- 本回答仅供参考，不构成诊疗建议
- 涉及药品剂量、禁忌、处方时，必须引用原文并提示「请咨询执业药师/医师」
- 禁止给出个性化诊断
```

### 4.3 营销路由附加

```
【营销合规】
- 涉及广告法禁止的绝对化用语时，主动规避并提示合规风险
- 数据引用必须来自参考资料，禁止虚构 ROI/转化率
```

---

## 5. API 契约摘要

| Method | Path | 说明 |
|--------|------|------|
| POST | /auth/login | JWT |
| POST | /documents/upload | multipart, async task_id |
| GET | /documents | 列表+状态 |
| DELETE | /documents/{id} | 软删+向量清理 |
| POST | /chat/completions | SSE 流式问答 |
| GET | /conversations | 历史 |
| POST | /feedback | 👍/👎 |
| GET | /audit/logs | admin |
| GET | /health | 健康检查 |

**Chat Request**:

```json
{
  "conversation_id": "uuid|null",
  "message": "用户问题",
  "knowledge_base_id": "uuid",
  "stream": true
}
```

**Chat Response (final done event)**:

```json
{
  "answer": "...",
  "sources": [
    {"doc_id":"","chunk_id":"","page":1,"score":0.91,"excerpt":"..."}
  ],
  "route": "medical",
  "refused": false,
  "tokens_used": 456
}
```

---

## 6. 测试策略

| 层级 | 工具 | 范围 |
|------|------|------|
| 单元 | pytest | parser, chunker, fusion, rerank, guardrails |
| 集成 | pytest + testcontainers | DB, Redis, Milvus |
| API | httpx AsyncClient | auth, tenant isolation |
| E2E | pytest | upload → chat → sources |
| 回归 | JSONL Bad Cases | 每次 Loop-∞ 必跑 |

**幻觉回归用例（必须 PASS）**:

1. 知识库无「2025年营收」→ 拒答
2. 知识库有「产品A价格100元」→ 回答含 100 元 + source
3. 医疗「阿司匹林剂量」→ 含免责声明
4. 租户隔离：A 问 B 的文档 → 拒答或空 sources

---

## 7. 政策与商业映射（文档/README 必含）

| 计划书条款 | 系统佐证 |
|------------|----------|
| 算力补贴 50% | LiteLLM 调用日志 + 月度 token 报表导出 |
| 数据补贴 30% | 医疗/营销标注数据集 + Bad Case JSONL |
| 零幻觉强溯源 | Citation Guardrail + 审计日志 |
| 医疗/营销场景 | 路由 + 样例库 + 合规 prompt |
| 一人公司轻量 | Docker Compose 单机部署 |

---

## 8. Cursor 执行备忘

### 8.1 推荐工具链

| 任务 | Cursor 动作 |
|------|-------------|
| 读现有代码 | Read / Grep / SemanticSearch |
| 写代码 | Write / StrReplace |
| 跑测试 | Shell |
| 查依赖 | Shell `uv add` / `npm install` |
| 并行 | 多文件独立时 batch Read/Write |

### 8.2 禁止事项

- ❌ 不要 `git push` unless 用户要求
- ❌ 不要创建空文件占位
- ❌ 不要 `TODO` 代替实现（MVP 必须可运行）
- ❌ 不要在 Loop 中途 AskQuestion
- ❌ 不要引入需 GUI 的手动步骤作为唯一验证

### 8.3 启动命令（BUILD COMPLETE 时写入 README）

```powershell
cd enterprise-rag-kb
copy .env.example .env
docker compose up -d
cd backend && uv sync && uv run alembic upgrade head && uv run uvicorn app.main:app --reload --port 8000
cd ../frontend-admin && npm install && npm run dev
```

---

## 9. 隐性需求补全清单（已自动并入上文）

| 隐性需求 | 处理方式 |
|----------|----------|
| 海珠区四平台 API 差异 | LiteLLM 统一 + env 切换 |
| OPC 一人公司人力有限 | 单体 FastAPI + 模块化，非微服务 |
| 游戏场景（计划书提及） | router 预留 `game` 路由，Phase-2 |
| 演示/PPT 申报 | README 含架构图 mermaid + 截图占位 |
| 数据安全法 | 脱敏 + 审计 + 本地向量 + 合同模板占位 |
| SaaS 计费 | 预留 tenant quota 字段，Phase-2 Stripe/国内支付 |
| 语音/图片 | Uni-app + 后端 Whisper/OCR |
| 越用越聪明 | feedback → JSONL → 微调脚本占位 `scripts/export_finetune.py` |
| Windows 开发 | PowerShell 命令；路径兼容 |
| 99% 理解确认 | 本 Prompt 即完整规格；Loop-∞ 才询问满意度 |

---

## 10. 版本记录

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.0.0 | 2026-06-28 | 初版：Loop-0~8 + 开源基座 + Cursor 适配 |

---

*End of AGENT_LOOP_PROMPT.md*
