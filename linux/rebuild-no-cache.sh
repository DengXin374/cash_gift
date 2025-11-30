#!/bin/bash

# 清除 Docker 缓存并重新构建
# 用于解决 package-lock.json 更新后 Docker 仍使用旧缓存的问题

set -e

echo "=========================================="
echo "清除 Docker 缓存并重新构建"
echo "=========================================="

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 1. 停止所有容器
echo -e "${YELLOW}[1/5] 停止所有容器...${NC}"
docker-compose down

# 2. 清除构建缓存
echo -e "${YELLOW}[2/5] 清除 Docker 构建缓存...${NC}"
docker builder prune -f

# 3. 删除旧镜像（可选）
echo -e "${YELLOW}[3/5] 删除项目相关镜像...${NC}"
docker images | grep -E "cash_gift|cash-gift" | awk '{print $3}' | xargs -r docker rmi -f || true

# 4. 重新构建（不使用缓存）
echo -e "${YELLOW}[4/5] 重新构建镜像（不使用缓存）...${NC}"
docker-compose build --no-cache

# 5. 启动服务
echo -e "${YELLOW}[5/5] 启动服务...${NC}"
docker-compose up -d

# 6. 显示状态
echo ""
echo -e "${GREEN}=========================================="
echo "构建完成！"
echo "==========================================${NC}"
echo ""
docker-compose ps

echo ""
echo -e "${GREEN}✅ 所有服务已启动${NC}"
echo ""
echo "查看日志："
echo "  docker-compose logs -f [service_name]"
echo ""
echo "服务列表："
echo "  - backend: http://localhost:8000"
echo "  - admin: http://localhost:3000"
echo "  - postgres: localhost:5432"
echo "  - redis: localhost:6379"
