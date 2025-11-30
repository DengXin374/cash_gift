#!/bin/bash

# 一键部署脚本 (Linux)
# 用于在Ubuntu服务器上部署礼金记AI版

set -e  # 遇到错误立即退出

echo "========================================"
echo "礼金记 AI版 - 一键部署脚本"
echo "========================================"
echo ""

# 检查是否为root用户
if [ "$EUID" -eq 0 ]; then 
    echo "[警告] 不建议使用root用户运行此脚本"
    read -p "是否继续？(y/N): " continue
    if [[ ! "$continue" =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# 检查Docker是否安装
echo "[1/8] 检查Docker环境..."
if ! command -v docker &> /dev/null; then
    echo "[错误] Docker未安装，请先安装Docker"
    echo "安装命令: curl -fsSL https://get.docker.com | sh"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "[错误] Docker Compose未安装"
    echo "安装命令: sudo apt-get install docker-compose-plugin"
    exit 1
fi

echo "✓ Docker环境检查通过"

# 检查环境变量文件
echo "[2/8] 检查环境变量配置..."
if [ ! -f .env ]; then
    if [ -f .env.example ]; then
        echo "[提示] 复制 .env.example 到 .env"
        cp .env.example .env
        echo "[警告] 请编辑 .env 文件配置必要的环境变量"
        read -p "是否现在编辑？(Y/n): " edit
        if [[ ! "$edit" =~ ^[Nn]$ ]]; then
            ${EDITOR:-nano} .env
        fi
    else
        echo "[错误] 未找到 .env.example 文件"
        exit 1
    fi
fi

echo "✓ 环境变量配置完成"

# 停止现有容器
echo "[3/8] 停止现有容器..."
docker-compose down 2>/dev/null || true

# 拉取最新镜像
echo "[4/8] 拉取最新镜像..."
docker-compose pull

# 构建镜像
echo "[5/8] 构建应用镜像..."
docker-compose build

# 启动服务
echo "[6/8] 启动服务..."
docker-compose up -d

# 等待服务启动
echo "[7/8] 等待服务启动..."
sleep 10

# 初始化数据库
echo "[8/8] 初始化数据库..."
docker-compose exec -T backend alembic upgrade head
docker-compose exec -T backend python scripts/init-admin.py

echo ""
echo "========================================"
echo "✅ 部署完成！"
echo "========================================"
echo ""
echo "服务访问地址:"
echo "  - 后台管理: http://$(hostname -I | awk '{print $1}')/admin/"
echo "  - API文档: http://$(hostname -I | awk '{print $1}')/api/docs"
echo ""
echo "查看日志:"
echo "  docker-compose logs -f"
echo ""
echo "停止服务:"
echo "  docker-compose down"
echo ""
