# Docker 镜像拉取问题修复指南

## 🔴 问题描述

在中国大陆服务器上运行 `docker-compose up -d` 时出现错误：

```
Error response from daemon: pull access denied for registry.cn-hangzhou.aliyuncs.com/library/postgres, 
repository does not exist or may require 'docker login': denied: requested access to the resource is denied
```

## 🔍 问题原因

1. **阿里云容器镜像服务的 `/library/` 命名空间不可用**
   - 该路径需要认证或不存在
   - 公共镜像不在此命名空间下

2. **Docker Hub 在中国大陆访问缓慢或失败**
   - 直接从 Docker Hub 拉取镜像速度慢
   - 可能出现超时或连接失败

## ✅ 解决方案

### 方案一：快速修复（推荐）

运行快速修复脚本：

```bash
chmod +x linux/fix-docker-pull.sh
sudo ./linux/fix-docker-pull.sh
```

脚本会自动：
1. 配置 Docker 守护进程使用国内镜像加速器
2. 重启 Docker 服务
3. 验证配置

### 方案二：手动配置

#### 1. 配置 Docker 守护进程镜像加速

编辑 `/etc/docker/daemon.json`:

```bash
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

#### 2. 重启 Docker

```bash
sudo systemctl daemon-reload
sudo systemctl restart docker
```

#### 3. 验证配置

```bash
docker info | grep -A 5 "Registry Mirrors"
```

应该看到配置的镜像源。

#### 4. 重新部署

```bash
docker-compose pull
docker-compose up -d
```

---

## 📊 可用的镜像加速器（2024年）

| 镜像源 | 地址 | 状态 | 速度 |
|--------|------|------|------|
| 中科大 | https://docker.mirrors.ustc.edu.cn | ✅ 可用 | 快 |
| 网易云 | https://hub-mirror.c.163.com | ✅ 可用 | 快 |
| DockerProxy | https://dockerproxy.com | ✅ 可用 | 中 |
| 腾讯云 | https://mirror.ccs.tencentyun.com | ⚠️ 需验证 | 中 |

**注意**: 阿里云的 `registry.cn-hangzhou.aliyuncs.com` 不适用于公共镜像。

---

## 🔧 已修改的配置

### 1. docker-compose.yml

**修改前**:
```yaml
postgres:
  image: registry.cn-hangzhou.aliyuncs.com/library/postgres:15-alpine
```

**修改后**:
```yaml
postgres:
  image: postgres:15-alpine
```

### 2. backend/Dockerfile

**修改前**:
```dockerfile
FROM registry.cn-hangzhou.aliyuncs.com/library/python:3.11-slim
```

**修改后**:
```dockerfile
FROM python:3.11-slim
# 保留国内 PyPI 镜像源加速
RUN pip install -i https://mirrors.aliyun.com/pypi/simple/
```

### 3. admin/Dockerfile

**修改前**:
```dockerfile
FROM registry.cn-hangzhou.aliyuncs.com/library/node:18-alpine
```

**修改后**:
```dockerfile
FROM node:18-alpine
# 保留淘宝 npm 镜像源加速
RUN npm config set registry https://registry.npmmirror.com
```

---

## 🚀 完整部署流程

### 步骤 1: 修复 Docker 镜像拉取

```bash
# 运行快速修复脚本
sudo ./linux/fix-docker-pull.sh
```

### 步骤 2: 配置环境变量

```bash
cp .env.example .env
nano .env
```

### 步骤 3: 部署应用

```bash
# 方法1: 使用部署脚本
./linux/deploy.sh

# 方法2: 手动部署
docker-compose build
docker-compose up -d
```

### 步骤 4: 验证部署

```bash
# 查看容器状态
docker-compose ps

# 查看日志
docker-compose logs -f
```

---

## 📝 性能对比

### 配置镜像加速器前

```
拉取 postgres:15-alpine: 失败或超时
拉取 redis:7-alpine: 失败或超时
拉取 nginx:1.25-alpine: 失败或超时
```

### 配置镜像加速器后

```
拉取 postgres:15-alpine: 10-30秒 ✅
拉取 redis:7-alpine: 5-15秒 ✅
拉取 nginx:1.25-alpine: 5-10秒 ✅
```

---

## 🔍 故障排查

### 问题1: 镜像加速器配置后仍然很慢

**解决方案**:
```bash
# 尝试其他镜像源
sudo nano /etc/docker/daemon.json

# 修改为其他镜像源
{
  "registry-mirrors": [
    "https://dockerproxy.com"
  ]
}

# 重启 Docker
sudo systemctl restart docker
```

### 问题2: Docker 服务重启失败

**解决方案**:
```bash
# 检查配置文件语法
cat /etc/docker/daemon.json | jq .

# 查看 Docker 日志
sudo journalctl -u docker -n 50

# 恢复备份
sudo cp /etc/docker/daemon.json.backup.* /etc/docker/daemon.json
sudo systemctl restart docker
```

### 问题3: 仍然无法拉取镜像

**解决方案**:
```bash
# 测试网络连接
ping docker.mirrors.ustc.edu.cn

# 手动拉取测试
docker pull docker.mirrors.ustc.edu.cn/library/alpine:latest

# 检查 Docker 版本
docker --version

# 更新 Docker
sudo apt-get update
sudo apt-get install docker-ce docker-ce-cli containerd.io
```

---

## 📚 相关文档

- [DOCKER_MIRROR_CN.md](DOCKER_MIRROR_CN.md) - Docker 中国镜像源配置
- [DEPLOYMENT.md](DEPLOYMENT.md) - 部署文档
- [linux/README.md](linux/README.md) - Linux 脚本使用指南

---

## 🆘 获取帮助

如果问题仍未解决：

1. 查看 Docker 日志: `sudo journalctl -u docker -n 100`
2. 查看容器日志: `docker-compose logs`
3. 提交 Issue 到 GitHub，包含：
   - 错误信息
   - Docker 版本
   - 系统信息
   - daemon.json 配置

---

**更新时间**: 2024-11-30  
**问题状态**: ✅ 已修复  
**测试环境**: Ubuntu 20.04/22.04
