#!/bin/bash

# 日志查看脚本 (Linux)
# 用于查看Docker容器日志

echo "========================================"
echo "日志查看脚本"
echo "========================================"
echo ""

echo "选择要查看的日志:"
echo "[1] 所有服务"
echo "[2] 后端服务"
echo "[3] 前端服务"
echo "[4] Nginx"
echo "[5] PostgreSQL"
echo "[6] Redis"
echo ""

read -p "请选择 (1-6): " choice

case $choice in
    1)
        echo "查看所有服务日志..."
        docker-compose logs -f
        ;;
    2)
        echo "查看后端日志..."
        docker-compose logs -f backend
        ;;
    3)
        echo "查看前端日志..."
        docker-compose logs -f admin
        ;;
    4)
        echo "查看Nginx日志..."
        docker-compose logs -f nginx
        ;;
    5)
        echo "查看PostgreSQL日志..."
        docker-compose logs -f postgres
        ;;
    6)
        echo "查看Redis日志..."
        docker-compose logs -f redis
        ;;
    *)
        echo "[错误] 无效的选择"
        exit 1
        ;;
esac
