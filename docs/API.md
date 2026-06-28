# API 参考

Base URL: `http://localhost:8000/api/v1`

## 认证

### POST /auth/login

```json
{ "email": "admin@demo.com", "password": "admin123", "tenant_slug": "demo" }
```

### GET /auth/me

Header: `Authorization: Bearer <token>`

## 文档

### POST /documents/upload

multipart: `file`, `knowledge_base_id`

### GET /documents

### DELETE /documents/{id}

## 问答

### POST /chat/completions

```json
{
  "conversation_id": null,
  "message": "产品A价格多少",
  "knowledge_base_id": "22222222-2222-2222-2222-222222222222",
  "stream": true
}
```

SSE 事件: `token`, `source`, `refusal`, `done`

## 反馈

### POST /feedback

```json
{ "rating": -1, "question": "...", "answer": "...", "comment": "错误" }
```

## 审计

### GET /audit/logs (admin)

## 统计

### GET /stats

## 健康

### GET /health
