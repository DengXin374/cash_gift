# 快速参考卡片

## 🪟 Windows 快速命令

```batch
REM Git 操作
win\git-init.bat          # 初始化仓库
win\git-pull.bat          # 拉取代码
win\git-push.bat          # 提交代码
win\git-status.bat        # 查看状态
win\quick-commit.bat      # 快速提交
```

---

## 🐧 Linux 快速命令

### Git 操作
```bash
./linux/setup.sh          # 设置权限（首次）
./linux/git-init.sh       # 初始化仓库
./linux/git-pull.sh       # 拉取代码
./linux/git-push.sh       # 提交代码
./linux/git-status.sh     # 查看状态
./linux/quick-commit.sh   # 快速提交
```

### 服务器管理
```bash
./linux/deploy.sh         # 一键部署
./linux/server-status.sh  # 查看状态
./linux/server-restart.sh # 重启服务
./linux/logs.sh           # 查看日志
./linux/backup.sh         # 数据备份
```

---

## 📝 提交类型速查

| 类型 | 说明 | 示例 |
|------|------|------|
| feat | 新功能 | feat: 添加用户登录功能 |
| fix | Bug修复 | fix: 修复登录失败问题 |
| docs | 文档 | docs: 更新API文档 |
| style | 格式 | style: 统一代码缩进 |
| refactor | 重构 | refactor: 重构用户模块 |
| test | 测试 | test: 添加单元测试 |
| chore | 工具 | chore: 更新依赖版本 |

---

## 🔧 Docker 快速命令

```bash
# 查看容器状态
docker-compose ps

# 查看日志
docker-compose logs -f [service]

# 重启服务
docker-compose restart [service]

# 停止所有服务
docker-compose down

# 启动所有服务
docker-compose up -d

# 重新构建
docker-compose build

# 进入容器
docker-compose exec [service] bash
```

---

## 🆘 常见问题速查

### Windows

**脚本无法运行**
```batch
REM 右键 → 以管理员身份运行
```

**Git未安装**
```
下载: https://git-scm.com/download/win
```

### Linux

**权限错误**
```bash
chmod +x linux/*.sh
```

**Docker需要sudo**
```bash
sudo usermod -aG docker $USER
# 重新登录
```

**查看实时日志**
```bash
docker-compose logs -f
```

---

## 📊 服务端口

| 服务 | 端口 | 访问地址 |
|------|------|----------|
| Nginx | 80 | http://localhost |
| 后台管理 | - | http://localhost/admin/ |
| API文档 | - | http://localhost/api/docs |
| PostgreSQL | 5432 | localhost:5432 |
| Redis | 6379 | localhost:6379 |

---

## 🔗 重要链接

- **仓库**: https://github.com/DengXin374/cash_gift.git
- **文档**: [SCRIPTS_README.md](SCRIPTS_README.md)
- **Windows**: [win/SCRIPTS_SUMMARY.md](win/SCRIPTS_SUMMARY.md)
- **Linux**: [linux/README.md](linux/README.md)

---

**打印此页作为快速参考！**
