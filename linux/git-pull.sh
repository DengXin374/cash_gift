#!/bin/bash

# Git 拉取脚本 (Linux)
# 用于从远程仓库拉取最新代码

set -e  # 遇到错误立即退出

echo "========================================"
echo "Git 拉取脚本"
echo "========================================"
echo ""

# 显示当前分支
echo "当前分支:"
git branch --show-current
echo ""

# 检查是否有未提交的更改
echo "本地状态:"
git status --short
echo ""

# 询问是否继续
read -p "是否继续拉取代码？(Y/n): " continue
if [[ "$continue" =~ ^[Nn]$ ]]; then
    echo "操作已取消"
    exit 0
fi

echo ""
echo "[1/2] 获取远程更新..."
git fetch origin

echo "[2/2] 拉取并合并代码..."
git pull origin main

echo ""
echo "========================================"
echo "✅ 代码拉取成功！"
echo "========================================"
echo ""
