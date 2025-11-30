#!/bin/bash

# 服务器状态查看脚本 (Linux)
# 用于查看Docker容器和服务状态

echo "========================================"
echo "服务器状态"
echo "========================================"
echo ""

echo "【Docker 容器状态】"
docker-compose ps
echo ""

echo "【容器资源使用】"
docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}"
echo ""

echo "【磁盘使用】"
df -h | grep -E '^Filesystem|/$|/var'
echo ""

echo "【内存使用】"
free -h
echo ""

echo "【系统负载】"
uptime
echo ""

echo "【最近日志】"
echo "Backend:"
docker-compose logs --tail=5 backend 2>/dev/null || echo "  容器未运行"
echo ""
echo "Nginx:"
docker-compose logs --tail=5 nginx 2>/dev/null || echo "  容器未运行"
echo ""

echo "========================================"
