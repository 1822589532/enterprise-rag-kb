# 生产部署 Checklist

## 基础设施

- [ ] PostgreSQL 16 高可用
- [ ] Redis 7 持久化
- [ ] MinIO / S3 对象存储
- [ ] Milvus 2.4+ 集群（关闭 `USE_INMEMORY_VECTOR`）
- [ ] 反向代理 HTTPS (Nginx/Caddy)

## 安全配置

- [ ] 更换 `SECRET_KEY`
- [ ] 关闭 `USE_MOCK_LLM`
- [ ] 配置四平台 LiteLLM API Key
- [ ] 启用租户 token 预算熔断
- [ ] 审计日志归档

## 应用

- [ ] `DATABASE_URL` 指向生产 PG
- [ ] 运行数据库迁移
- [ ] 后端: `uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4`
- [ ] 前端: `npm run build` + 静态托管

## 监控

- [ ] /health 探针
- [ ] LiteLLM token 用量报表
- [ ] Bad Case JSONL 定期导出微调
