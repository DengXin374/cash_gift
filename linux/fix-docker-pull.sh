#!/bin/bash

# Docker 镜像拉取问题快速修复脚本
# 用于解决中国大陆 Docker 镜像拉取失败的问题

set -e

echo "========================================"
echo "Docker 镜像拉取问题快速修复"
echo "========================================"
echo ""

# 检查是否为root用户
if [ "$EUID" -ne 0 ]; then 
    echo "[提示] 需要root权限配置Docker守护进程"
    echo "将使用 sudo 执行..."
    echo ""
fi

echo "问题诊断:"
echo "- 阿里云容器镜像服务的 /library/ 命名空间不可用"
echo "- 需要配置 Docker 守护进程使用镜像加速器"
echo ""

echo "解决方案:"
echo "配置 Docker 守护进程使用国内镜像加速器"
echo ""

# 创建或更新 daemon.json
echo "[1/4] 配置 Docker 守护进程..."

sudo mkdir -p /etc/docker

# 备份现有配置
if [ -f /etc/docker/daemon.json ]; then
    sudo cp /etc/docker/daemon.json /etc/docker/daemon.json.backup.$(date +%Y%m%d_%H%M%S)
    echo "✓ 已备份现有配置"
fi

# 创建新配置（使用多个可用的镜像源）
sudo tee /etc/docker/daemon.json > /dev/null <<EOF
{
  "registry-mirrors": [
    "https://docker.mirrors.ustc.edu.cn",
    "https://hub-mirror.c.163.com",
    "https://dockerproxy.com"
  ],
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
EOF

echo "✓ 配置文件已创建"

echo "[2/4] 重启 Docker 服务..."
sudo systemctl daemon-reload
sudo systemctl restart docker

echo "✓ Docker 服务已重启"

echo "[3/4] 等待 Docker 启动..."
sleep 3

echo "[4/4] 验证配置..."
if docker info | grep -A 5 "Registry Mirrors" | grep -q "docker.mirrors"; then
    echo "✓ 镜像加速器配置成功"
    echo ""
    echo "已配置的镜像源:"
    docker info | grep -A 5 "Registry Mirrors"
else
    echo "[警告] 无法验证镜像源配置"
fi

echo ""
echo "========================================"
echo "✅ 修复完成！"
echo "========================================"
echo ""
echo "现在可以重新部署:"
echo "  docker-compose pull"
echo "  docker-compose up -d"
echo ""
echo "或使用部署脚本:"
echo "  ./linux/deploy.sh"
echo ""
