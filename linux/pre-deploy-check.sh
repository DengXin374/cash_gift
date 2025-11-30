#!/bin/bash

# 部署前检查脚本
# 检查所有必要的环境和配置

echo "========================================"
echo "部署前环境检查"
echo "========================================"
echo ""

ERRORS=0
WARNINGS=0

# 检查1: Docker
echo "[1/10] 检查 Docker..."
if command -v docker &> /dev/null; then
    DOCKER_VERSION=$(docker --version)
    echo "✓ Docker 已安装: $DOCKER_VERSION"
else
    echo "✗ Docker 未安装"
    ERRORS=$((ERRORS + 1))
fi

# 检查2: Docker Compose
echo "[2/10] 检查 Docker Compose..."
if command -v docker-compose &> /dev/null; then
    COMPOSE_VERSION=$(docker-compose --version)
    echo "✓ Docker Compose 已安装: $COMPOSE_VERSION"
else
    echo "✗ Docker Compose 未安装"
    ERRORS=$((ERRORS + 1))
fi

# 检查3: Docker 服务状态
echo "[3/10] 检查 Docker 服务..."
if systemctl is-active --quiet docker; then
    echo "✓ Docker 服务运行中"
else
    echo "✗ Docker 服务未运行"
    ERRORS=$((ERRORS + 1))
fi

# 检查4: Docker 镜像加速器
echo "[4/10] 检查 Docker 镜像加速器..."
if [ -f /etc/docker/daemon.json ] && grep -q "registry-mirrors" /etc/docker/daemon.json; then
    echo "✓ Docker 镜像加速器已配置"
    MIRRORS=$(grep -A 3 "registry-mirrors" /etc/docker/daemon.json | grep "http" | wc -l)
    echo "  已配置 $MIRRORS 个镜像源"
else
    echo "⚠ Docker 镜像加速器未配置（建议配置）"
    WARNINGS=$((WARNINGS + 1))
fi

# 检查5: 环境变量文件
echo "[5/10] 检查环境变量文件..."
if [ -f .env ]; then
    echo "✓ .env 文件存在"
    
    # 检查必要的配置项
    REQUIRED_VARS=("POSTGRES_PASSWORD" "REDIS_PASSWORD" "SECRET_KEY" "KIMI_API_KEY")
    for var in "${REQUIRED_VARS[@]}"; do
        if grep -q "^${var}=" .env && ! grep -q "^${var}=your-" .env && ! grep -q "^${var}=$" .env; then
            echo "  ✓ $var 已配置"
        else
            echo "  ✗ $var 未配置或使用默认值"
            ERRORS=$((ERRORS + 1))
        fi
    done
else
    echo "✗ .env 文件不存在"
    ERRORS=$((ERRORS + 1))
fi

# 检查6: 磁盘空间
echo "[6/10] 检查磁盘空间..."
DISK_AVAIL=$(df -BG . | tail -1 | awk '{print $4}' | sed 's/G//')
if [ "$DISK_AVAIL" -ge 20 ]; then
    echo "✓ 磁盘空间充足: ${DISK_AVAIL}GB 可用"
else
    echo "⚠ 磁盘空间不足: ${DISK_AVAIL}GB 可用（建议至少20GB）"
    WARNINGS=$((WARNINGS + 1))
fi

# 检查7: 内存
echo "[7/10] 检查内存..."
MEM_TOTAL=$(free -g | grep Mem | awk '{print $2}')
if [ "$MEM_TOTAL" -ge 4 ]; then
    echo "✓ 内存充足: ${MEM_TOTAL}GB"
else
    echo "⚠ 内存不足: ${MEM_TOTAL}GB（建议至少4GB）"
    WARNINGS=$((WARNINGS + 1))
fi

# 检查8: 端口占用
echo "[8/10] 检查端口占用..."
PORTS=(80 443 5432 6379 8000 8080)
PORT_ISSUES=0
for port in "${PORTS[@]}"; do
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo "  ⚠ 端口 $port 已被占用"
        PORT_ISSUES=$((PORT_ISSUES + 1))
    fi
done
if [ $PORT_ISSUES -eq 0 ]; then
    echo "✓ 所有端口可用"
else
    echo "⚠ $PORT_ISSUES 个端口被占用（可能导致冲突）"
    WARNINGS=$((WARNINGS + 1))
fi

# 检查9: Git 仓库
echo "[9/10] 检查 Git 仓库..."
if [ -d .git ]; then
    echo "✓ Git 仓库已初始化"
    REMOTE=$(git remote get-url origin 2>/dev/null || echo "")
    if [ -n "$REMOTE" ]; then
        echo "  远程仓库: $REMOTE"
    fi
else
    echo "⚠ Git 仓库未初始化（不影响部署）"
    WARNINGS=$((WARNINGS + 1))
fi

# 检查10: 网络连接
echo "[10/10] 检查网络连接..."
if ping -c 1 docker.mirrors.ustc.edu.cn &> /dev/null; then
    echo "✓ 网络连接正常"
else
    echo "⚠ 无法连接到镜像源（可能影响镜像拉取）"
    WARNINGS=$((WARNINGS + 1))
fi

echo ""
echo "========================================"
echo "检查完成"
echo "========================================"
echo ""
echo "错误: $ERRORS"
echo "警告: $WARNINGS"
echo ""

if [ $ERRORS -gt 0 ]; then
    echo "❌ 发现 $ERRORS 个错误，请先解决后再部署"
    echo ""
    echo "常见解决方案:"
    echo "  - 安装 Docker: curl -fsSL https://get.docker.com | sh"
    echo "  - 配置环境变量: cp .env.example .env && nano .env"
    echo "  - 配置镜像加速: sudo ./linux/fix-docker-pull.sh"
    echo ""
    exit 1
fi

if [ $WARNINGS -gt 0 ]; then
    echo "⚠️  发现 $WARNINGS 个警告，建议处理后再部署"
    echo ""
    read -p "是否继续部署？(y/N): " continue
    if [[ ! "$continue" =~ ^[Yy]$ ]]; then
        echo "部署已取消"
        exit 0
    fi
fi

echo "✅ 环境检查通过，可以开始部署！"
echo ""
