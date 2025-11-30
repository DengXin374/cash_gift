# 礼金记 AI版 - Docker 部署指南

## 目录

- [系统要求](#系统要求)
- [快速开始](#快速开始)
- [环境配置](#环境配置)
- [部署步骤](#部署步骤)
- [服务管理](#服务管理)
- [故障排查](#故障排查)
- [生产环境建议](#生产环境建议)

---

## 系统要求

### 硬件要求

- **CPU**: 2核心或以上
- **内存**: 4GB RAM 或以上（推荐 8GB）
- **磁盘**: 20GB 可用空间或以上
- **网络**: 稳定的互联网连接

### 软件要求

- **Docker**: 20.10.0 或以上
- **Docker Compose**: 2.0.0 或以上
- **操作系统**: 
  - Linux (Ubuntu 20.04+, CentOS 8+, Debian 11+)
  - macOS 11+
  - Windows 10/11 with WSL2

### 验证安装

```bash
# 检查 Docker 版本
docker --version

# 检查 Docker Compose 版本
docker-compose --version

# 验证 Docker 运行状态
docker ps
```

---

## 快速开始

### 🇨🇳 中国大陆用户优化

本项目已针对中国大陆服务器优化，使用国内镜像源加速构建：
- **Docker镜像**: 阿里云容器镜像服务
- **Python包**: 阿里云PyPI镜像  
- **Node.js包**: 淘宝npm镜像

**构建速度提升**: 10-20倍 🚀

详细说明请查看 [DOCKER_MIRROR_CN.md](DOCKER_MIRROR_CN.md)

**可选：配置Docker守护进程镜像加速**
```bash
sudo ./linux/setup-docker-mirror.sh
```

---

### 1. 克隆项目

```bash
git clone https://github.com/DengXin374/cash_gift.git
cd cash_gift
```

### 2. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑环境变量（必须修改）
nano .env
```

**必须修改的配置项：**

```env
# 数据库密码（必须修改）
POSTGRES_PASSWORD=your-secure-password-here

# Redis密码（必须修改）
REDIS_PASSWORD=your-redis-password-here

# JWT密钥（必须修改，至少32字符）
SECRET_KEY=your-secret-key-change-in-production-min-32-chars

# 微信小程序配置（必须配置）
WECHAT_APP_ID=your-wechat-app-id
WECHAT_APP_SECRET=your-wechat-app-secret

# KIMI AI配置（必须配置）
KIMI_API_KEY=your-kimi-api-key
```

### 3. 启动服务

```bash
# 构建并启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f
```

### 4. 初始化数据库

```bash
# 运行数据库迁移
docker-compose exec backend alembic upgrade head

# 初始化管理员账号
docker-compose exec backend python scripts/init-admin.py
```

### 5. 访问系统

- **后台管理系统**: http://localhost/admin/
  - 默认账号: `admin`
  - 默认密码: `admin123` （⚠️ 请立即修改）

- **API文档**: http://localhost/api/docs

---

## 环境配置

### 环境变量说明

#### 数据库配置

```env
POSTGRES_DB=cash_gift_ai          # 数据库名称
POSTGRES_USER=postgres            # 数据库用户名
POSTGRES_PASSWORD=***             # 数据库密码（必须修改）
POSTGRES_PORT=5432                # 数据库端口
```

#### Redis配置

```env
REDIS_PASSWORD=***                # Redis密码（必须修改）
REDIS_PORT=6379                   # Redis端口
```

#### 后端配置

```env
BACKEND_PORT=8000                 # 后端服务端口
SECRET_KEY=***                    # JWT密钥（必须修改，至少32字符）
ACCESS_TOKEN_EXPIRE_MINUTES=1440  # 访问令牌过期时间（分钟）
REFRESH_TOKEN_EXPIRE_DAYS=7       # 刷新令牌过期时间（天）
```

#### 微信小程序配置

```env
WECHAT_APP_ID=***                 # 微信小程序AppID
WECHAT_APP_SECRET=***             # 微信小程序AppSecret
```

#### KIMI AI配置

```env
KIMI_API_KEY=***                  # KIMI API密钥
KIMI_BASE_URL=https://api.moonshot.cn/v1  # KIMI API地址
KIMI_MODEL=moonshot-v1-8k         # 使用的模型
```

#### 前端配置

```env
ADMIN_PORT=8080                   # 管理后台端口
```

#### Nginx配置

```env
NGINX_HTTP_PORT=80                # HTTP端口
NGINX_HTTPS_PORT=443              # HTTPS端口
```

#### CORS配置

```env
CORS_ORIGINS=http://localhost:3000,http://localhost:8080,https://yourdomain.com
```

---

## 部署步骤

### 开发环境部署

```bash
# 1. 配置环境变量
cp .env.example .env
nano .env

# 2. 启动服务
docker-compose up -d

# 3. 查看日志
docker-compose logs -f backend

# 4. 初始化数据库
docker-compose exec backend alembic upgrade head
docker-compose exec backend python scripts/init-admin.py
```

### 生产环境部署

```bash
# 1. 配置环境变量（生产环境）
cp .env.example .env.production
nano .env.production

# 2. 使用生产配置启动
docker-compose --env-file .env.production up -d

# 3. 配置SSL证书（推荐）
# 将SSL证书放置在 nginx/ssl/ 目录
# 修改 nginx/conf.d/default.conf 启用HTTPS配置

# 4. 初始化数据库
docker-compose exec backend alembic upgrade head
docker-compose exec backend python scripts/init-admin.py

# 5. 修改默认管理员密码
# 登录后台管理系统立即修改密码
```

---

## 服务管理

### 启动服务

```bash
# 启动所有服务
docker-compose up -d

# 启动特定服务
docker-compose up -d backend
docker-compose up -d admin
```

### 停止服务

```bash
# 停止所有服务
docker-compose stop

# 停止特定服务
docker-compose stop backend
```

### 重启服务

```bash
# 重启所有服务
docker-compose restart

# 重启特定服务
docker-compose restart backend
```

### 查看服务状态

```bash
# 查看所有服务状态
docker-compose ps

# 查看服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f backend
docker-compose logs -f postgres
```

### 进入容器

```bash
# 进入后端容器
docker-compose exec backend bash

# 进入数据库容器
docker-compose exec postgres psql -U postgres -d cash_gift_ai

# 进入Redis容器
docker-compose exec redis redis-cli -a your-redis-password
```

### 清理和重建

```bash
# 停止并删除所有容器
docker-compose down

# 删除所有容器和卷（⚠️ 会删除数据）
docker-compose down -v

# 重新构建镜像
docker-compose build --no-cache

# 重新构建并启动
docker-compose up -d --build
```

---

## 故障排查

### 常见问题

#### 1. 数据库连接失败

**症状**: 后端服务无法连接到数据库

**解决方案**:
```bash
# 检查数据库服务状态
docker-compose ps postgres

# 查看数据库日志
docker-compose logs postgres

# 验证数据库连接
docker-compose exec postgres psql -U postgres -d cash_gift_ai -c "SELECT 1"

# 检查环境变量
docker-compose exec backend env | grep DATABASE
```

#### 2. Redis连接失败

**症状**: 缓存功能不可用

**解决方案**:
```bash
# 检查Redis服务状态
docker-compose ps redis

# 查看Redis日志
docker-compose logs redis

# 测试Redis连接
docker-compose exec redis redis-cli -a your-redis-password ping
```

#### 3. 端口冲突

**症状**: 服务启动失败，提示端口已被占用

**解决方案**:
```bash
# 查看端口占用
netstat -tulpn | grep :8000
netstat -tulpn | grep :5432

# 修改 .env 文件中的端口配置
BACKEND_PORT=8001
POSTGRES_PORT=5433
```

#### 4. 内存不足

**症状**: 容器频繁重启或OOM错误

**解决方案**:
```bash
# 查看容器资源使用
docker stats

# 增加Docker内存限制（docker-compose.yml）
services:
  backend:
    mem_limit: 2g
    mem_reservation: 1g
```

#### 5. 权限问题

**症状**: 文件写入失败或权限拒绝

**解决方案**:
```bash
# 修复文件权限
sudo chown -R 1000:1000 backend/
sudo chown -R 1000:1000 admin/

# 检查容器内用户
docker-compose exec backend id
```

### 日志查看

```bash
# 查看所有服务日志
docker-compose logs

# 实时查看日志
docker-compose logs -f

# 查看最近100行日志
docker-compose logs --tail=100

# 查看特定服务日志
docker-compose logs backend
docker-compose logs postgres
docker-compose logs redis
docker-compose logs nginx
```

### 健康检查

```bash
# 检查所有服务健康状态
docker-compose ps

# 检查后端API健康
curl http://localhost:8000/health

# 检查管理后台健康
curl http://localhost:8080/health

# 检查Nginx健康
curl http://localhost/health
```

---

## 生产环境建议

### 安全配置

1. **修改默认密码**
   - 数据库密码
   - Redis密码
   - 管理员密码
   - JWT密钥

2. **启用HTTPS**
   ```bash
   # 获取SSL证书（Let's Encrypt）
   certbot certonly --standalone -d yourdomain.com
   
   # 配置Nginx使用SSL
   # 编辑 nginx/conf.d/default.conf
   ```

3. **配置防火墙**
   ```bash
   # 只开放必要端口
   ufw allow 80/tcp
   ufw allow 443/tcp
   ufw enable
   ```

4. **限制数据库访问**
   - 不要暴露数据库端口到公网
   - 使用强密码
   - 定期备份数据

### 性能优化

1. **数据库优化**
   ```yaml
   # docker-compose.yml
   postgres:
     command: postgres -c shared_buffers=256MB -c max_connections=200
   ```

2. **Redis优化**
   ```yaml
   # docker-compose.yml
   redis:
     command: redis-server --maxmemory 512mb --maxmemory-policy allkeys-lru
   ```

3. **Nginx优化**
   - 启用Gzip压缩
   - 配置缓存策略
   - 使用CDN加速静态资源

### 监控和日志

1. **日志管理**
   ```yaml
   # docker-compose.yml
   services:
     backend:
       logging:
         driver: "json-file"
         options:
           max-size: "10m"
           max-file: "3"
   ```

2. **监控工具**
   - Prometheus + Grafana
   - ELK Stack (Elasticsearch, Logstash, Kibana)
   - Docker Stats

### 备份策略

1. **数据库备份**
   ```bash
   # 创建备份脚本
   #!/bin/bash
   BACKUP_DIR="/backups"
   DATE=$(date +%Y%m%d_%H%M%S)
   
   docker-compose exec -T postgres pg_dump -U postgres cash_gift_ai > \
     $BACKUP_DIR/backup_$DATE.sql
   
   # 保留最近7天的备份
   find $BACKUP_DIR -name "backup_*.sql" -mtime +7 -delete
   ```

2. **定时备份**
   ```bash
   # 添加到crontab
   0 2 * * * /path/to/backup-script.sh
   ```

### 扩展性

1. **水平扩展**
   ```bash
   # 扩展后端服务实例
   docker-compose up -d --scale backend=3
   ```

2. **负载均衡**
   - 使用Nginx upstream配置
   - 配置健康检查
   - 实现会话保持

---

## 维护操作

### 更新应用

```bash
# 1. 拉取最新代码
git pull origin main

# 2. 重新构建镜像
docker-compose build

# 3. 停止旧服务
docker-compose down

# 4. 启动新服务
docker-compose up -d

# 5. 运行数据库迁移
docker-compose exec backend alembic upgrade head
```

### 数据迁移

```bash
# 导出数据
docker-compose exec -T postgres pg_dump -U postgres cash_gift_ai > backup.sql

# 导入数据
docker-compose exec -T postgres psql -U postgres cash_gift_ai < backup.sql
```

### 清理磁盘空间

```bash
# 清理未使用的镜像
docker image prune -a

# 清理未使用的卷
docker volume prune

# 清理未使用的网络
docker network prune

# 清理所有未使用的资源
docker system prune -a
```

---

## 技术支持

如遇到问题，请：

1. 查看日志: `docker-compose logs -f`
2. 检查服务状态: `docker-compose ps`
3. 查阅本文档的故障排查部分
4. 提交Issue到项目仓库

---

## 附录

### 目录结构

```
cash-gift-ai/
├── backend/              # 后端服务
│   ├── app/             # 应用代码
│   ├── alembic/         # 数据库迁移
│   ├── tests/           # 测试代码
│   ├── Dockerfile       # 后端Dockerfile
│   └── pyproject.toml   # Python依赖
├── admin/               # 管理后台
│   ├── src/            # 前端代码
│   ├── Dockerfile      # 前端Dockerfile
│   ├── nginx.conf      # Nginx配置
│   └── package.json    # Node依赖
├── nginx/              # Nginx配置
│   ├── nginx.conf      # 主配置
│   └── conf.d/         # 站点配置
├── scripts/            # 初始化脚本
│   ├── init-db.sql     # 数据库初始化
│   ├── init-admin.py   # 管理员初始化
│   └── run-migrations.sh
├── docker-compose.yml  # Docker Compose配置
├── .env.example        # 环境变量模板
└── DEPLOYMENT.md       # 本文档
```

### 端口映射

| 服务 | 容器端口 | 主机端口 | 说明 |
|------|---------|---------|------|
| Backend | 8000 | 8000 | FastAPI后端 |
| Admin | 8080 | 8080 | 管理后台 |
| PostgreSQL | 5432 | 5432 | 数据库 |
| Redis | 6379 | 6379 | 缓存 |
| Nginx | 80 | 80 | HTTP |
| Nginx | 443 | 443 | HTTPS |

### 有用的命令

```bash
# 查看容器资源使用
docker stats

# 查看容器详细信息
docker inspect <container_name>

# 导出容器日志
docker-compose logs > logs.txt

# 备份数据卷
docker run --rm -v cash-gift-ai_postgres_data:/data -v $(pwd):/backup \
  alpine tar czf /backup/postgres-backup.tar.gz /data

# 恢复数据卷
docker run --rm -v cash-gift-ai_postgres_data:/data -v $(pwd):/backup \
  alpine tar xzf /backup/postgres-backup.tar.gz -C /
```

---

**版本**: 1.0.0  
**更新日期**: 2024年11月  
**维护者**: Cash Gift AI Team
