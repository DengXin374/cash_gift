#!/bin/bash

# Git 状态查看脚本 (Linux)
# 用于查看Git仓库状态

echo "========================================"
echo "Git 状态查看"
echo "========================================"
echo ""

echo "当前分支:"
git branch --show-current
echo ""

echo "远程仓库:"
git remote -v
echo ""

echo "本地更改:"
git status
echo ""

echo "最近提交:"
git log --oneline -5
echo ""

echo "========================================"
