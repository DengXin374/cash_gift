# Linux 脚本使用指南

## 📋 脚本列表

### Git 操作脚本

| 脚本 | 功能 | 使用场景 |
|------|------|----------|
| `git-init.sh` | 初始化Git仓库 | 首次使用 |
| `git-pull.sh` | 拉取远程代码 | 同步更新 |
| `git-push.sh` | 提交并推送代码 | 提交更改 |
| `git-status.sh` | 查看Git状态 | 检查状态 |
| `quick-commit.sh` | 快速提交（带类型） | 规范提交 |

### 服务器管理脚本

| 脚本 | 功能 | 使用场景 |
|------|------|----------|
| `deploy.sh` | 一键部署 | 首次部署/更新部署 |
| `server-status.sh` | 查看服务状态 | 监控服务 |
| `server-restart.sh` | 重启服务 | 服务异常 |
| `logs.sh` | 查看日志 | 调试问题 |
| `backup.sh` | 数据备份 | 定期备份 |

### 工具脚本

| 脚本 | 功能 | 使用场景 |
|------|------|----------|
| `setup.sh` | 设置脚本权限 | 首次使用 |

---

## 🚀 快速开始

### 1. 首次使用

```bash
# 进入项目目录
cd /path/to/cash_gift

# 设置脚本执行权限
chmod +x linux/*.sh
# 或运行
./linux/setup.sh

# 初始化Git仓库
./linux/git-init.sh

# 拉取远程代码（如果有）
./linux/git-pull.sh
```

### 2. 部署应用

```bash
# 一键部署
./linux/deploy.sh

# 查看服务状态
./linux/server-status.sh

# 查看日志
./linux/logs.sh
```

### 3. 日常开发

```bash
# 拉取最新代码
./linux/git-pull.sh

# 开发功能...

# 快速提交
./linux/quick-commit.sh

# 或使用普通提交
./linux/git-push.sh
```

---

## 📝 详细说明

### Git 操作脚本

#### git-init.sh - Git初始化
```bash
./linux/git-init.sh
```
**功能**:
- 初始化本地Git仓库
- 添加远程仓库: https://github.com/DengXin374/cash_gift.git
- 设置默认分支为main
- 获取远程仓库信息

**使用场景**: 首次使用或重新配置远程仓库

---

#### git-pull.sh - 拉取代码
```bash
./linux/git-pull.sh
```
**功能**:
- 显示当前分支和状态
- 获取远程更新
- 拉取并合并代码

**使用场景**: 同步团队最新代码

---

#### git-push.sh - 提交代码
```bash
./linux/git-push.sh
```
**功能**:
- 添加所有更改
- 提交更改（需输入提交信息）
- 拉取远程更新
- 推送到远程仓库

**使用场景**: 提交本地更改

---

#### quick-commit.sh - 快速提交
```bash
./linux/quick-commit.sh
```
**功能**:
- 选择提交类型（feat/fix/docs等）
- 输入描述
- 自动生成规范的提交信息
- 提交并推送

**提交类型**:
1. feat - 新功能
2. fix - Bug修复
3. docs - 文档更新
4. style - 代码格式
5. refactor - 代码重构
6. test - 测试相关
7. chore - 构建/工具
8. 自定义

**使用场景**: 规范化提交信息

---

#### git-status.sh - 查看状态
```bash
./linux/git-status.sh
```
**功能**:
- 显示当前分支
- 显示远程仓库
- 显示本地更改
- 显示最近提交

**使用场景**: 检查Git状态

---

### 服务器管理脚本

#### deploy.sh - 一键部署
```bash
./linux/deploy.sh
```
**功能**:
1. 检查Docker环境
2. 检查环境变量配置
3. 停止现有容器
4. 拉取最新镜像
5. 构建应用镜像
6. 启动服务
7. 初始化数据库

**使用场景**: 
- 首次部署应用
- 更新部署

**注意事项**:
- 需要先配置 `.env` 文件
- 需要Docker和Docker Compose环境

---

#### server-status.sh - 服务状态
```bash
./linux/server-status.sh
```
**功能**:
- Docker容器状态
- 容器资源使用（CPU、内存）
- 磁盘使用情况
- 系统内存使用
- 系统负载
- 最近日志

**使用场景**: 监控服务运行状态

---

#### server-restart.sh - 重启服务
```bash
./linux/server-restart.sh
```
**功能**:
- 重启所有服务
- 重启单个服务（后端/前端/Nginx）
- 重新构建并重启

**使用场景**: 
- 服务异常需要重启
- 配置更改后重启
- 代码更新后重启

---

#### logs.sh - 查看日志
```bash
./linux/logs.sh
```
**功能**:
- 查看所有服务日志
- 查看单个服务日志
- 实时跟踪日志

**可选服务**:
1. 所有服务
2. 后端服务
3. 前端服务
4. Nginx
5. PostgreSQL
6. Redis

**使用场景**: 调试问题、查看错误信息

---

#### backup.sh - 数据备份
```bash
./linux/backup.sh
```
**功能**:
1. 备份PostgreSQL数据库
2. 备份环境变量文件
3. 备份Docker配置
4. 压缩备份文件
5. 自动清理旧备份（保留7天）

**备份位置**: `./backups/backup_YYYYMMDD_HHMMSS.tar.gz`

**恢复方法**:
```bash
# 解压备份
tar -xzf backups/backup_YYYYMMDD_HHMMSS.tar.gz -C backups/

# 恢复数据库
docker-compose exec -T postgres psql -U postgres app_db < backups/backup_YYYYMMDD_HHMMSS_database.sql
```

**使用场景**: 
- 定期数据备份
- 重大更新前备份
- 迁移前备份

---

## ⚙️ 环境要求

### 系统要求
- Ubuntu 18.04+ 或其他Linux发行版
- Bash 4.0+
- 4GB+ RAM
- 20GB+ 磁盘空间

### 软件要求
- Git
- Docker 20.10+
- Docker Compose 2.0+

### 安装Docker
```bash
# 安装Docker
curl -fsSL https://get.docker.com | sh

# 安装Docker Compose
sudo apt-get install docker-compose-plugin

# 将当前用户添加到docker组
sudo usermod -aG docker $USER

# 重新登录使权限生效
```

---

## 🔧 配置说明

### 环境变量配置

首次部署前需要配置 `.env` 文件：

```bash
# 复制示例文件
cp .env.example .env

# 编辑配置
nano .env
```

**必须配置的变量**:
- `POSTGRES_PASSWORD` - 数据库密码
- `REDIS_PASSWORD` - Redis密码
- `SECRET_KEY` - JWT密钥
- `WECHAT_APP_ID` - 微信AppID
- `WECHAT_APP_SECRET` - 微信AppSecret
- `KIMI_API_KEY` - KIMI AI密钥

---

## 📊 定时任务

### 设置自动备份

使用crontab设置每天凌晨2点自动备份：

```bash
# 编辑crontab
crontab -e

# 添加以下行
0 2 * * * cd /path/to/cash_gift && ./linux/backup.sh >> /var/log/backup.log 2>&1
```

### 设置自动拉取代码

每小时检查并拉取最新代码：

```bash
0 * * * * cd /path/to/cash_gift && ./linux/git-pull.sh >> /var/log/git-pull.log 2>&1
```

---

## 🔒 安全建议

1. **不要使用root用户运行服务**
2. **定期更新系统和Docker**
3. **使用强密码**
4. **配置防火墙**
5. **定期备份数据**
6. **监控日志文件**

### 配置防火墙

```bash
# 允许HTTP和HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# 允许SSH（如果需要）
sudo ufw allow 22/tcp

# 启用防火墙
sudo ufw enable
```

---

## 🐛 故障排查

### 容器无法启动

```bash
# 查看容器日志
./linux/logs.sh

# 查看容器状态
docker-compose ps

# 重启服务
./linux/server-restart.sh
```

### 数据库连接失败

```bash
# 检查PostgreSQL容器
docker-compose ps postgres

# 查看PostgreSQL日志
docker-compose logs postgres

# 重启PostgreSQL
docker-compose restart postgres
```

### 磁盘空间不足

```bash
# 清理Docker镜像
docker system prune -a

# 清理旧备份
find ./backups -name "backup_*.tar.gz" -mtime +7 -delete
```

---

## 📖 相关文档

- [项目README](../README.md)
- [部署指南](../DEPLOYMENT.md)
- [Git使用指南](../GIT_USAGE.md)
- [Windows脚本](../SCRIPTS_SUMMARY.md)

---

## 🆘 常见问题

### Q: 脚本没有执行权限？
```bash
chmod +x linux/*.sh
```

### Q: Docker命令需要sudo？
```bash
sudo usermod -aG docker $USER
# 重新登录
```

### Q: 如何查看实时日志？
```bash
docker-compose logs -f
```

### Q: 如何停止所有服务？
```bash
docker-compose down
```

---

**更新时间**: 2024-11-30  
**仓库地址**: https://github.com/DengXin374/cash_gift.git
