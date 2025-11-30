#!/bin/bash

# Git 提交脚本 (Linux)
# 用于提交本地更改并推送到远程仓库

set -e  # 遇到错误立即退出

echo "========================================"
echo "Git 提交脚本"
echo "========================================"
echo ""

# 检查是否有未提交的更改
echo "本地更改:"
git status --short
echo ""

echo "当前分支:"
git branch --show-current
echo ""

# 提示输入提交信息
read -p "请输入提交信息 (直接回车使用默认信息): " commit_msg
if [ -z "$commit_msg" ]; then
    commit_msg="Update: 代码更新"
fi

echo ""
echo "[1/4] 添加所有更改到暂存区..."
git add .

echo "[2/4] 提交更改..."
git commit -m "$commit_msg" || echo "[提示] 没有需要提交的更改"

echo "[3/4] 拉取远程更新..."
if ! git pull origin main --rebase; then
    echo "[错误] 拉取远程更新失败，可能存在冲突"
    echo "请手动解决冲突后再次运行此脚本"
    exit 1
fi

echo "[4/4] 推送到远程仓库..."
git push origin main

echo ""
echo "========================================"
echo "✅ 代码提交成功！"
echo "========================================"
echo ""
