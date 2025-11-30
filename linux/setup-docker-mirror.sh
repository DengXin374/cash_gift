#!/bin/bash

# Docker 镜像源配置脚本 (Linux)
# 用于配置 Docker 守护进程使用中国镜像源

set -e

echo "========================================"
echo "Docker 镜像源配置脚本"
echo "========================================"
echo ""

# 检查是否为root用户
if [ "$EUID" -ne 0 ]; then 
    echo "[错误] 此脚本需要root权限运行"
    echo "请使用: sudo ./linux/setup-docker-mirror.sh"
    exit 1
fi

# 检查Docker是否安装
if ! command -v docker &> /dev/null; then
    echo "[错误] Docker未安装"
    echo "请先安装Docker: curl -fsSL https://get.docker.com | sh"
    exit 1
fi

echo "选择镜像源:"
echo "[1] 中科大（推荐）"
echo "[2] 网易云"
echo "[3] DockerProxy"
echo "[4] 腾讯云"
echo "[5] 全部配置（推荐）"
echo ""

read -p "请选择 (1-5): " choice

# 定义镜像源（2024年可用的镜像源）
USTC="https://docker.mirrors.ustc.edu.cn"
NETEASE="https://hub-mirror.c.163.com"
ALIYUN="https://dockerproxy.com"
TENCENT="https://mirror.ccs.tencentyun.com"

# 根据选择设置镜像源
case $choice in
    1)
        MIRRORS="[\"$USTC\"]"
        ;;
    2)
        MIRRORS="[\"$NETEASE\"]"
        ;;
    3)
        MIRRORS="[\"$ALIYUN\"]"
        ;;
    4)
        MIRRORS="[\"$TENCENT\"]"
        ;;
    5)
        MIRRORS="[\"$USTC\", \"$NETEASE\", \"$ALIYUN\"]"
        ;;
    *)
        echo "[错误] 无效的选择"
        exit 1
        ;;
esac

echo ""
echo "[1/4] 备份现有配置..."
if [ -f /etc/docker/daemon.json ]; then
    cp /etc/docker/daemon.json /etc/docker/daemon.json.backup.$(date +%Y%m%d_%H%M%S)
    echo "✓ 已备份到 /etc/docker/daemon.json.backup.*"
fi

echo "[2/4] 创建配置文件..."
mkdir -p /etc/docker

# 创建或更新配置
cat > /etc/docker/daemon.json <<EOF
{
  "registry-mirrors": $MIRRORS,
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
EOF

echo "✓ 配置文件已创建"

echo "[3/4] 重启Docker服务..."
systemctl daemon-reload
systemctl restart docker

echo "✓ Docker服务已重启"

echo "[4/4] 验证配置..."
sleep 2

if docker info | grep -A 10 "Registry Mirrors" | grep -q "registry"; then
    echo "✓ 镜像源配置成功"
    echo ""
    echo "已配置的镜像源:"
    docker info | grep -A 10 "Registry Mirrors"
else
    echo "[警告] 无法验证镜像源配置"
fi

echo ""
echo "========================================"
echo "✅ 配置完成！"
echo "========================================"
echo ""
echo "测试镜像拉取:"
echo "  docker pull registry.cn-hangzhou.aliyuncs.com/library/alpine:latest"
echo ""
