# Docker 缓存问题修复指南

## 🔍 问题描述

当更新 `package-lock.json` 等依赖文件后，Docker 构建仍然报错找不到文件。

**错误信息**：
```
npm ci` command can only install with an existing package-lock.json
```

**原因**：Docker 使用了旧的缓存层，即使 git pull 拉取了新文件。

## ✅ 解决方案

### 方案 1：快速修复（推荐）

在服务器上执行：

```bash
# 1. 拉取最新代码
git pull

# 2. 清除缓存并重新构建
chmod +x linux/rebuild-no-cache.sh
./linux/rebuild-no-cache.sh
```

### 方案 2：手动清除缓存

```bash
# 1. 停止服务
docker-compose down

# 2. 清除构建缓存
docker builder prune -f

# 3. 删除旧镜像（可选）
docker images | grep cash_gift | awk '{print $3}' | xargs docker rmi -f

# 4. 重新构建（不使用缓存）
docker-compose build --no-cache

# 5. 启动服务
docker-compose up -d
```

### 方案 3：使用环境变量

```bash
# 设置环境变量后部署
REBUILD_NO_CACHE=1 ./linux/deploy.sh
```

## 🔧 验证步骤

### 1. 确认文件已拉取

```bash
# 检查 package-lock.json 是否存在
ls -la admin/package-lock.json
ls -la miniprogram/package-lock.json

# 查看文件修改时间
stat admin/package-lock.json
```

### 2. 检查 .dockerignore

确保 `.dockerignore` 没有忽略 `package-lock.json`：

```bash
cat admin/.dockerignore | grep -i lock
# 应该没有输出
```

### 3. 查看 Docker 构建日志

```bash
# 查看详细构建过程
docker-compose build --no-cache --progress=plain
```

## 📊 常见问题

### Q1: 为什么 git pull 后还是用旧缓存？

**A**: Docker 的缓存机制基于层的内容哈希。如果 COPY 命令之前的层没有变化，Docker 会认为后续层也不需要重新构建。

### Q2: 什么时候需要清除缓存？

**A**: 以下情况需要清除缓存：
- 更新了 package.json 或 package-lock.json
- 更新了 requirements.txt 或 pyproject.toml
- 修改了 Dockerfile 中的 COPY 命令
- 构建过程出现奇怪的缓存问题

### Q3: 清除缓存会影响什么？

**A**: 
- ✅ 会重新下载所有依赖（时间较长）
- ✅ 确保使用最新的文件
- ❌ 不会影响运行中的容器
- ❌ 不会删除数据卷

## 🎯 预防措施

### 1. 始终提交 lockfile

```bash
# 确保 lockfile 被提交
git add package-lock.json
git add package-lock.json
git commit -m "更新依赖锁文件"
```

### 2. 使用 .dockerignore 正确配置

```dockerignore
# ❌ 不要忽略 lockfile
# package-lock.json

# ✅ 只忽略不需要的文件
node_modules/
dist/
*.log
```

### 3. 定期清理 Docker

```bash
# 清理未使用的镜像和缓存
docker system prune -a -f

# 查看磁盘使用
docker system df
```

## 📝 相关文件

- `linux/rebuild-no-cache.sh` - 清除缓存重新构建脚本
- `linux/deploy.sh` - 部署脚本（支持 REBUILD_NO_CACHE 环境变量）
- `admin/.dockerignore` - Docker 忽略文件配置
- `admin/Dockerfile` - Admin 构建配置

## 🔗 相关文档

- [DOCKER_FIX_GUIDE.md](DOCKER_FIX_GUIDE.md) - Docker 问题修复指南
- [SERVER_QUICK_FIX.md](SERVER_QUICK_FIX.md) - 服务器快速修复
- [DEPLOYMENT.md](DEPLOYMENT.md) - 完整部署文档
