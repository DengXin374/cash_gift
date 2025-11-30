#!/bin/bash

# 服务重启脚本 (Linux)
# 用于重启Docker服务

set -e

echo "========================================"
echo "服务重启脚本"
echo "========================================"
echo ""

echo "选择重启方式:"
echo "[1] 重启所有服务"
echo "[2] 仅重启后端"
echo "[3] 仅重启前端"
echo "[4] 仅重启Nginx"
echo "[5] 重新构建并重启"
echo ""

read -p "请选择 (1-5): " choice

case $choice in
    1)
        echo "重启所有服务..."
        docker-compose restart
        ;;
    2)
        echo "重启后端服务..."
        docker-compose restart backend
        ;;
    3)
        echo "重启前端服务..."
        docker-compose restart admin
        ;;
    4)
        echo "重启Nginx..."
        docker-compose restart nginx
        ;;
    5)
        echo "重新构建并重启..."
        docker-compose down
        docker-compose build
        docker-compose up -d
        ;;
    *)
        echo "[错误] 无效的选择"
        exit 1
        ;;
esac

echo ""
echo "等待服务启动..."
sleep 5

echo ""
echo "服务状态:"
docker-compose ps

echo ""
echo "========================================"
echo "✅ 重启完成！"
echo "========================================"
echo ""
