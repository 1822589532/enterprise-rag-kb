# 智知库演示脚本
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "=== 智知库 Demo ===" -ForegroundColor Cyan

if (-not (Test-Path ".env")) { Copy-Item ".env.example" ".env" }

Write-Host "[1/4] 启动 Docker 服务..."
docker compose up -d

Write-Host "[2/4] 安装后端依赖并运行测试..."
Set-Location backend
pip install -e ".[dev]" -q
$env:USE_INMEMORY_VECTOR = "true"
$env:USE_MOCK_LLM = "true"
pytest tests -q

Write-Host "[3/4] 启动 API (后台)..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; uvicorn app.main:app --port 8000"

Set-Location ..\frontend-admin
Write-Host "[4/4] 构建前端..."
npm install --silent
npm run build

Write-Host "`nDemo 就绪:" -ForegroundColor Green
Write-Host "  API:   http://localhost:8000/docs"
Write-Host "  Admin: npm run dev (frontend-admin)"
Write-Host "  账号:  admin@demo.com / admin123"
