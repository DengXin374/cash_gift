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

# 运行部署前检查
if [ -f ./linux/pre-deploy-check.sh ]; then
    echo "运行部署前检查..."
    echo ""
    bash ./linux/pre-deploy-check.sh
    if [ $? -ne 0 ]; then
        exit 1
    fi
    echo ""
fi

# 检查Docker是否安装
echo "[1/9] 检查Docker环境..."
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

# 检查Docker镜像加速器配置
echo "[2/9] 检查Docker镜像加速器..."
if [ -f /etc/docker/daemon.json ] && grep -q "registry-mirrors" /etc/docker/daemon.json; then
    echo "✓ Docker镜像加速器已配置"
else
    echo "[警告] Docker镜像加速器未配置"
    echo "[提示] 建议先配置镜像加速器以提高构建速度"
    read -p "是否现在配置？(Y/n): " config_mirror
    if [[ ! "$config_mirror" =~ ^[Nn]$ ]]; then
        if [ -f ./linux/fix-docker-pull.sh ]; then
            sudo ./linux/fix-docker-pull.sh
        else
            echo "[提示] 请手动运行: sudo ./linux/fix-docker-pull.sh"
        fi
    fi
fi

# 检查环境变量文件
echo "[3/9] 检查环境变量配置..."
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
echo "[4/9] 停止现有容器..."
docker-compose down 2>/dev/null || true

# 拉取最新镜像
echo "[5/9] 拉取最新镜像..."
docker-compose pull

# 构建镜像
echo "[6/9] 构建应用镜像..."
docker-compose build

# 启动服务
echo "[7/9] 启动服务..."
docker-compose up -d

# 等待服务启动
echo "[8/9] 等待服务启动..."
sleep 10

# 初始化数据库
echo "[9/9] 初始化数据库..."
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
