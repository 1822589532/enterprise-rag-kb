# 智知库 — 一键启动开发环境
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot\..\..

if (-not (Test-Path "backend\.env")) {
    Copy-Item ".env.example" "backend\.env"
}

Write-Host "启动后端 API (8000)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList @(
    "-NoExit", "-Command",
    "cd '$PWD\backend'; `$env:USE_INMEMORY_VECTOR='true'; `$env:USE_MOCK_LLM='true'; `$env:DATABASE_URL='sqlite+aiosqlite:///./zhizhikb.db'; uvicorn app.main:app --host 127.0.0.1 --port 8000"
)

Start-Sleep -Seconds 3

Write-Host "启动前端 Admin (5173)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList @(
    "-NoExit", "-Command",
    "cd '$PWD\frontend-admin'; npm run dev -- --host 127.0.0.1 --port 5173"
)

Start-Sleep -Seconds 4

Write-Host ""
Write-Host "=== 智知库已启动 ===" -ForegroundColor Green
Write-Host "  管理端: http://127.0.0.1:5173/"
Write-Host "  API:    http://127.0.0.1:8000/docs"
Write-Host "  账号:   admin@demo.com / admin123"
Write-Host ""
Start-Process "http://127.0.0.1:5173/"
