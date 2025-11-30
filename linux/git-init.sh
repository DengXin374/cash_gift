#!/bin/bash

# Git 初始化脚本 (Linux)
# 用于初始化Git仓库并关联远程仓库

set -e  # 遇到错误立即退出

echo "========================================"
echo "Git 初始化脚本"
echo "========================================"
echo ""

# 检查是否已经是Git仓库
if [ -d .git ]; then
    echo "[提示] 当前目录已经是Git仓库"
    echo ""
    git remote -v
    echo ""
    read -p "是否重新配置远程仓库？(y/N): " reinit
    if [[ ! "$reinit" =~ ^[Yy]$ ]]; then
        echo "操作已取消"
        exit 0
    fi
    git remote remove origin 2>/dev/null || true
fi

echo "[1/5] 初始化Git仓库..."
if [ ! -d .git ]; then
    git init
fi

echo "[2/5] 添加远程仓库..."
git remote add origin https://github.com/DengXin374/cash_gift.git

echo "[3/5] 设置默认分支为main..."
git branch -M main 2>/dev/null || true

echo "[4/5] 获取远程仓库信息..."
git fetch origin

echo "[5/5] 设置上游分支..."
git branch --set-upstream-to=origin/main main 2>/dev/null || true

echo ""
echo "========================================"
echo "✅ Git仓库初始化成功！"
echo "========================================"
echo ""
echo "远程仓库: https://github.com/DengXin374/cash_gift.git"
echo "当前分支: main"
echo ""
echo "下一步:"
echo "  - 运行 ./linux/git-pull.sh 拉取远程代码"
echo "  - 或运行 ./linux/git-push.sh 提交本地代码"
echo ""
