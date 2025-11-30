# Linux 脚本创建总结

## ✅ 已创建的脚本

### 📁 目录结构

```
linux/
├── git-init.sh          # Git初始化脚本
├── git-pull.sh          # 代码拉取脚本
├── git-push.sh          # 代码提交脚本
├── git-status.sh        # 状态查看脚本
├── quick-commit.sh      # 快速提交脚本
├── deploy.sh            # 一键部署脚本
├── server-status.sh     # 服务状态查看
├── server-restart.sh    # 服务重启脚本
├── logs.sh              # 日志查看脚本
├── backup.sh            # 数据备份脚本
├── setup.sh             # 权限设置脚本
└── README.md            # 使用指南
```

---

## 📊 脚本统计

| 类别 | 脚本数量 | 总大小 |
|------|----------|--------|
| Git操作 | 5个 | ~6KB |
| 服务器管理 | 5个 | ~8KB |
| 工具脚本 | 1个 | ~1KB |
| 文档 | 1个 | ~15KB |
| **总计** | **12个** | **~30KB** |

---

## 🎯 功能对比

### Git 操作脚本

| 功能 | Windows | Linux | 说明 |
|------|---------|-------|------|
| 初始化仓库 | ✅ git-init.bat | ✅ git-init.sh | 关联远程仓库 |
| 拉取代码 | ✅ git-pull.bat | ✅ git-pull.sh | 同步更新 |
| 提交代码 | ✅ git-push.bat | ✅ git-push.sh | 推送更改 |
| 查看状态 | ✅ git-status.bat | ✅ git-status.sh | 检查状态 |
| 快速提交 | ✅ quick-commit.bat | ✅ quick-commit.sh | 规范提交 |

### 服务器管理脚本

| 功能 | Windows | Linux | 说明 |
|------|---------|-------|------|
| 一键部署 | ❌ | ✅ deploy.sh | Docker部署 |
| 服务状态 | ❌ | ✅ server-status.sh | 监控服务 |
| 重启服务 | ❌ | ✅ server-restart.sh | 重启容器 |
| 查看日志 | ❌ | ✅ logs.sh | 调试问题 |
| 数据备份 | ❌ | ✅ backup.sh | 定期备份 |

---

## 🚀 使用流程

### 首次部署流程

```bash
# 1. 克隆仓库
git clone https://github.com/DengXin374/cash_gift.git
cd cash_gift

# 2. 设置脚本权限
chmod +x linux/*.sh
# 或
./linux/setup.sh

# 3. 配置环境变量
cp .env.example .env
nano .env

# 4. 一键部署
./linux/deploy.sh

# 5. 查看状态
./linux/server-status.sh
```

### 日常开发流程

```bash
# 1. 拉取最新代码
./linux/git-pull.sh

# 2. 开发功能...

# 3. 快速提交
./linux/quick-commit.sh

# 4. 部署更新
./linux/deploy.sh
```

### 运维管理流程

```bash
# 查看服务状态
./linux/server-status.sh

# 查看日志
./linux/logs.sh

# 重启服务
./linux/server-restart.sh

# 数据备份
./linux/backup.sh
```

---

## 📝 脚本详细说明

### 1. git-init.sh
**功能**: 初始化Git仓库并关联远程仓库

**执行步骤**:
1. 检查是否已是Git仓库
2. 初始化Git仓库
3. 添加远程仓库
4. 设置默认分支为main
5. 获取远程信息
6. 设置上游分支

**使用场景**: 首次使用或重新配置

---

### 2. git-pull.sh
**功能**: 从远程仓库拉取最新代码

**执行步骤**:
1. 显示当前分支和状态
2. 询问是否继续
3. 获取远程更新
4. 拉取并合并代码

**使用场景**: 同步团队代码

---

### 3. git-push.sh
**功能**: 提交本地更改并推送

**执行步骤**:
1. 显示本地更改
2. 输入提交信息
3. 添加所有更改
4. 提交更改
5. 拉取远程更新（rebase）
6. 推送到远程仓库

**使用场景**: 提交代码

---

### 4. git-status.sh
**功能**: 查看Git仓库状态

**显示信息**:
- 当前分支
- 远程仓库
- 本地更改
- 最近5次提交

**使用场景**: 检查状态

---

### 5. quick-commit.sh
**功能**: 带类型选择的快速提交

**提交类型**:
1. feat - 新功能
2. fix - Bug修复
3. docs - 文档更新
4. style - 代码格式
5. refactor - 代码重构
6. test - 测试相关
7. chore - 构建/工具
8. 自定义

**使用场景**: 规范化提交

---

### 6. deploy.sh
**功能**: 一键部署应用

**执行步骤**:
1. 检查Docker环境
2. 检查环境变量配置
3. 停止现有容器
4. 拉取最新镜像
5. 构建应用镜像
6. 启动服务
7. 等待服务启动
8. 初始化数据库

**使用场景**: 
- 首次部署
- 更新部署

**注意事项**:
- 需要Docker和Docker Compose
- 需要配置.env文件

---

### 7. server-status.sh
**功能**: 查看服务器和容器状态

**显示信息**:
- Docker容器状态
- 容器资源使用（CPU、内存）
- 磁盘使用情况
- 系统内存使用
- 系统负载
- 最近日志

**使用场景**: 监控服务

---

### 8. server-restart.sh
**功能**: 重启Docker服务

**重启选项**:
1. 重启所有服务
2. 仅重启后端
3. 仅重启前端
4. 仅重启Nginx
5. 重新构建并重启

**使用场景**: 
- 服务异常
- 配置更改
- 代码更新

---

### 9. logs.sh
**功能**: 查看Docker容器日志

**可选服务**:
1. 所有服务
2. 后端服务
3. 前端服务
4. Nginx
5. PostgreSQL
6. Redis

**使用场景**: 调试问题

---

### 10. backup.sh
**功能**: 数据备份

**备份内容**:
1. PostgreSQL数据库
2. 环境变量文件
3. Docker配置文件

**备份特性**:
- 自动压缩
- 自动清理旧备份（保留7天）
- 时间戳命名

**使用场景**: 
- 定期备份
- 重大更新前
- 迁移前

---

### 11. setup.sh
**功能**: 设置脚本执行权限

**执行操作**:
- 为所有.sh文件添加执行权限
- 显示权限设置结果

**使用场景**: 首次使用

---

## 🔧 技术特性

### Bash 特性使用

1. **错误处理**: `set -e` 遇到错误立即退出
2. **用户交互**: `read -p` 提示用户输入
3. **条件判断**: `if [[ ]]` 进行条件检查
4. **case语句**: 多选项菜单
5. **函数**: 代码复用
6. **变量**: 参数传递

### 安全特性

1. **权限检查**: 检查是否为root用户
2. **确认提示**: 重要操作前确认
3. **错误处理**: 完善的错误提示
4. **日志记录**: 操作日志输出

---

## 📊 与Windows脚本对比

| 特性 | Windows (.bat) | Linux (.sh) |
|------|----------------|-------------|
| 语法 | 批处理 | Bash Shell |
| 错误处理 | errorlevel | set -e |
| 用户输入 | set /p | read -p |
| 条件判断 | if/else | if [[ ]] |
| 多选菜单 | if链 | case语句 |
| 服务器管理 | ❌ | ✅ |
| Docker集成 | ❌ | ✅ |

---

## 🎓 学习资源

### Bash 脚本学习

- [Bash脚本教程](https://wangdoc.com/bash/)
- [Shell脚本编程](https://www.runoob.com/linux/linux-shell.html)
- [Advanced Bash-Scripting Guide](https://tldp.org/LDP/abs/html/)

### Docker 学习

- [Docker官方文档](https://docs.docker.com/)
- [Docker Compose文档](https://docs.docker.com/compose/)

---

## 🔮 未来改进

### 计划功能

1. **自动化测试脚本**
   - 单元测试运行
   - 集成测试运行
   - 性能测试

2. **监控脚本**
   - 性能监控
   - 告警通知
   - 日志分析

3. **CI/CD集成**
   - GitHub Actions
   - 自动部署
   - 自动测试

4. **数据库管理**
   - 数据库迁移
   - 数据恢复
   - 数据清理

---

## 📞 支持

如有问题或建议，请：
1. 查看 [linux/README.md](linux/README.md)
2. 查看 [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
3. 提交 Issue 到 GitHub

---

**创建时间**: 2024-11-30  
**仓库地址**: https://github.com/DengXin374/cash_gift.git  
**维护者**: Cash Gift AI Team
