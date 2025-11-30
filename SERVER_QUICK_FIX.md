# 服务器部署快速修复指南

## 🔴 错误：镜像拉取失败

### 错误信息
```
Error response from daemon: pull access denied for registry.cn-hangzhou.aliyuncs.com/library/postgres
```

### ⚡ 快速修复（3步）

```bash
# 步骤1: 运行修复脚本
sudo ./linux/fix-docker-pull.sh

# 步骤2: 重新部署
docker-compose pull
docker-compose up -d

# 步骤3: 验证
docker-compose ps
```

---

## 📋 完整部署流程

### 1. 克隆代码

```bash
git clone https://github.com/DengXin374/cash_gift.git
cd cash_gift
```

### 2. 设置脚本权限

```bash
chmod +x linux/*.sh
```

### 3. 修复 Docker 镜像拉取

```bash
sudo ./linux/fix-docker-pull.sh
```

### 4. 配置环境变量

```bash
cp .env.example .env
nano .env
```

**必须修改的配置**:
```env
POSTGRES_PASSWORD=你的数据库密码
REDIS_PASSWORD=你的Redis密码
SECRET_KEY=至少32字符的密钥
KIMI_API_KEY=你的KIMI_API密钥
WECHAT_APP_ID=你的微信AppID
WECHAT_APP_SECRET=你的微信AppSecret
```

### 5. 一键部署

```bash
./linux/deploy.sh
```

### 6. 验证部署

```bash
# 查看容器状态
docker-compose ps

# 查看日志
docker-compose logs -f

# 访问服务
curl http://localhost/api/health
```

---

## 🔧 手动修复步骤

如果快速修复脚本失败，可以手动执行：

### 1. 配置 Docker 镜像加速器

```bash
# 创建配置文件
sudo mkdir -p /etc/docker

# 编辑配置
sudo nano /etc/docker/daemon.json
```

添加以下内容：

```json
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
```

### 2. 重启 Docker

```bash
sudo systemctl daemon-reload
sudo systemctl restart docker
```

### 3. 验证配置

```bash
docker info | grep -A 5 "Registry Mirrors"
```

应该看到配置的镜像源。

### 4. 测试镜像拉取

```bash
docker pull postgres:15-alpine
docker pull redis:7-alpine
docker pull nginx:1.25-alpine
```

### 5. 部署应用

```bash
docker-compose build
docker-compose up -d
```

---

## 🔍 常见问题

### Q1: 镜像拉取仍然很慢

**原因**: 镜像加速器不稳定或网络问题

**解决**:
```bash
# 尝试其他镜像源
sudo nano /etc/docker/daemon.json

# 修改为单个最快的镜像源
{
  "registry-mirrors": [
    "https://dockerproxy.com"
  ]
}

# 重启 Docker
sudo systemctl restart docker
```

### Q2: 容器启动失败

**原因**: 端口被占用或配置错误

**解决**:
```bash
# 查看端口占用
sudo lsof -i :80
sudo lsof -i :5432

# 查看容器日志
docker-compose logs backend
docker-compose logs postgres

# 检查配置
cat .env
```

### Q3: 数据库初始化失败

**原因**: 数据库未就绪或密码错误

**解决**:
```bash
# 等待数据库启动
sleep 10

# 手动初始化
docker-compose exec backend alembic upgrade head
docker-compose exec backend python scripts/init-admin.py

# 检查数据库连接
docker-compose exec postgres psql -U postgres -d app_db -c "\dt"
```

### Q4: 权限错误

**原因**: 文件权限或 Docker 权限问题

**解决**:
```bash
# 添加当前用户到 docker 组
sudo usermod -aG docker $USER

# 重新登录使权限生效
exit
# 重新SSH登录

# 或使用 sudo
sudo docker-compose up -d
```

---

## 📊 系统要求检查

### 最低要求

| 项目 | 最低要求 | 推荐配置 |
|------|----------|----------|
| CPU | 2核 | 4核+ |
| 内存 | 4GB | 8GB+ |
| 磁盘 | 20GB | 50GB+ |
| 系统 | Ubuntu 18.04+ | Ubuntu 22.04 |

### 检查命令

```bash
# CPU
lscpu | grep "^CPU(s):"

# 内存
free -h

# 磁盘
df -h

# 系统版本
lsb_release -a
```

---

## 🚀 快速命令参考

### 部署相关

```bash
# 完整部署
./linux/deploy.sh

# 部署前检查
./linux/pre-deploy-check.sh

# 修复镜像拉取
sudo ./linux/fix-docker-pull.sh
```

### 服务管理

```bash
# 查看状态
./linux/server-status.sh

# 查看日志
./linux/logs.sh

# 重启服务
./linux/server-restart.sh

# 数据备份
./linux/backup.sh
```

### Docker 命令

```bash
# 查看容器
docker-compose ps

# 查看日志
docker-compose logs -f [service]

# 重启服务
docker-compose restart [service]

# 停止服务
docker-compose down

# 重新构建
docker-compose build --no-cache
```

---

## 📞 获取帮助

### 文档

- [DOCKER_FIX_GUIDE.md](DOCKER_FIX_GUIDE.md) - Docker 问题修复指南
- [DEPLOYMENT.md](DEPLOYMENT.md) - 完整部署文档
- [linux/README.md](linux/README.md) - Linux 脚本使用指南

### 日志查看

```bash
# Docker 服务日志
sudo journalctl -u docker -n 50

# 容器日志
docker-compose logs --tail=100 backend
docker-compose logs --tail=100 postgres

# 系统日志
sudo tail -f /var/log/syslog
```

### 联系支持

如果问题仍未解决，请提交 Issue 到 GitHub，包含：
1. 错误信息截图
2. Docker 版本: `docker --version`
3. 系统信息: `uname -a`
4. daemon.json 配置: `cat /etc/docker/daemon.json`

---

**更新时间**: 2024-11-30  
**适用系统**: Ubuntu 18.04+  
**仓库地址**: https://github.com/DengXin374/cash_gift.git
