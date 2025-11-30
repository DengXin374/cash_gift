# 服务器端修复命令

## 🚀 立即执行（复制粘贴）

在服务器上依次执行以下命令：

```bash
# 1. 进入项目目录
cd /home/ubuntu/cash_gift

# 2. 拉取最新代码
git pull

# 3. 赋予脚本执行权限
chmod +x linux/*.sh

# 4. 清除缓存并重新构建
./linux/rebuild-no-cache.sh
```

## 📋 详细步骤说明

### 步骤 1: 拉取最新代码

```bash
cd /home/ubuntu/cash_gift
git pull
```

**预期输出**：
```
Updating bb225c7..6dce64d
Fast-forward
 DOCKER_CACHE_FIX.md          | 150 ++++++++++++++++++
 linux/deploy.sh              |   8 +-
 linux/rebuild-no-cache.sh    |  60 +++++++
 3 files changed, 213 insertions(+), 19 deletions(-)
```

### 步骤 2: 验证文件已更新

```bash
# 检查 package-lock.json 是否存在
ls -lh admin/package-lock.json
ls -lh miniprogram/package-lock.json

# 检查新脚本是否存在
ls -lh linux/rebuild-no-cache.sh
```

### 步骤 3: 执行修复脚本

```bash
# 赋予执行权限
chmod +x linux/rebuild-no-cache.sh

# 执行脚本
./linux/rebuild-no-cache.sh
```

**脚本会自动完成**：
1. ✅ 停止所有容器
2. ✅ 清除 Docker 构建缓存
3. ✅ 删除旧镜像
4. ✅ 重新构建（不使用缓存）
5. ✅ 启动服务

### 步骤 4: 验证部署

```bash
# 查看容器状态
docker-compose ps

# 查看日志
docker-compose logs -f backend
docker-compose logs -f admin
```

## ⚡ 快速命令（一行）

```bash
cd /home/ubuntu/cash_gift && git pull && chmod +x linux/*.sh && ./linux/rebuild-no-cache.sh
```

## 🔍 故障排查

### 如果 git pull 失败

```bash
# 查看状态
git status

# 如果有未提交的更改
git stash
git pull
git stash pop
```

### 如果构建仍然失败

```bash
# 查看详细构建日志
docker-compose build --no-cache --progress=plain admin

# 检查磁盘空间
df -h

# 清理 Docker 系统
docker system prune -a -f
```

### 如果服务启动失败

```bash
# 查看具体错误
docker-compose logs backend
docker-compose logs admin

# 重启特定服务
docker-compose restart backend
docker-compose restart admin
```

## 📊 预期结果

### 成功的构建输出

```
[+] Building 120.5s (25/25) FINISHED
 => [admin builder 1/7] FROM docker.io/library/node:18-alpine
 => [admin builder 4/7] COPY package*.json ./
 => [admin builder 5/7] RUN npm ci --only=production  ✅
 => [admin builder 6/7] COPY . .
 => [admin builder 7/7] RUN npm run build
 => [admin stage-1 3/4] COPY --from=builder /app/dist /usr/share/nginx/html
```

### 成功的服务状态

```
NAME                    STATUS              PORTS
cash_gift-backend-1     Up 2 minutes        0.0.0.0:8000->8000/tcp
cash_gift-admin-1       Up 2 minutes        0.0.0.0:3000->80/tcp
cash_gift-postgres-1    Up 2 minutes        0.0.0.0:5432->5432/tcp
cash_gift-redis-1       Up 2 minutes        0.0.0.0:6379->6379/tcp
```

## 🎯 验证服务

```bash
# 检查后端 API
curl http://localhost:8000/api/health

# 检查前端
curl http://localhost:3000

# 检查数据库连接
docker-compose exec postgres psql -U postgres -d cash_gift -c "SELECT 1;"
```

## 📞 需要帮助？

如果遇到问题，请提供以下信息：

```bash
# 系统信息
uname -a
docker --version
docker-compose --version

# 错误日志
docker-compose logs --tail=50 backend
docker-compose logs --tail=50 admin

# 磁盘空间
df -h
docker system df
```
