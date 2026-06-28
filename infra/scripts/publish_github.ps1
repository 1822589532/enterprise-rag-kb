# 登录 GitHub 后运行此脚本，创建公开仓库并推送
# 用法: .\infra\scripts\publish_github.ps1

$ErrorActionPreference = "Stop"
$RepoName = "enterprise-rag-kb"
$Root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
Set-Location $Root

$gh = "C:\Program Files\GitHub CLI\gh.exe"
if (-not (Test-Path $gh)) { $gh = "gh" }

& $gh auth status
if ($LASTEXITCODE -ne 0) {
    Write-Host "请先登录: gh auth login -h github.com -p https -w"
    exit 1
}

git branch -M main 2>$null
& $gh repo create $RepoName --public --source=. --remote=origin --push --description "智知库 ZhiZhiKB - 企业 RAG 知识库问答系统"

$user = (& $gh api user -q .login)
Write-Host ""
Write-Host "仓库地址: https://github.com/$user/$RepoName"
Write-Host "克隆命令: git clone https://github.com/$user/$RepoName.git"
