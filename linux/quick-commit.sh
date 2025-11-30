#!/bin/bash

# 快速提交脚本 (Linux)
# 带类型选择的快速提交

set -e  # 遇到错误立即退出

echo "========================================"
echo "快速提交脚本"
echo "========================================"
echo ""

echo "选择提交类型:"
echo "[1] feat: 新功能"
echo "[2] fix: Bug修复"
echo "[3] docs: 文档更新"
echo "[4] style: 代码格式"
echo "[5] refactor: 代码重构"
echo "[6] test: 测试相关"
echo "[7] chore: 构建/工具"
echo "[8] 自定义"
echo ""

read -p "请选择 (1-8): " choice

case $choice in
    1) prefix="feat" ;;
    2) prefix="fix" ;;
    3) prefix="docs" ;;
    4) prefix="style" ;;
    5) prefix="refactor" ;;
    6) prefix="test" ;;
    7) prefix="chore" ;;
    8) prefix="" ;;
    *)
        echo "[错误] 无效的选择"
        exit 1
        ;;
esac

echo ""
read -p "请输入描述: " description
if [ -z "$description" ]; then
    echo "[错误] 描述不能为空"
    exit 1
fi

if [ -z "$prefix" ]; then
    commit_msg="$description"
else
    commit_msg="$prefix: $description"
fi

echo ""
echo "提交信息: $commit_msg"
echo ""
read -p "确认提交？(Y/n): " confirm
if [[ "$confirm" =~ ^[Nn]$ ]]; then
    echo "操作已取消"
    exit 0
fi

echo ""
echo "[1/4] 添加所有更改..."
git add .

echo "[2/4] 提交更改..."
git commit -m "$commit_msg"

echo "[3/4] 拉取远程更新..."
if ! git pull origin main --rebase; then
    echo "[错误] 拉取失败，可能存在冲突"
    exit 1
fi

echo "[4/4] 推送到远程仓库..."
git push origin main

echo ""
echo "========================================"
echo "✅ 提交成功！"
echo "========================================"
echo ""
