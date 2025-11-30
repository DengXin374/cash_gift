# Git 和服务器管理脚本

本项目提供了两套完整的脚本：Windows批处理脚本和Linux Shell脚本。

## 📁 目录结构

```
.
├── win/                    # Windows 脚本目录
│   ├── git-init.bat       # Git初始化
│   ├── git-pull.bat       # 拉取代码
│   ├── git-push.bat       # 提交代码
│   ├── git-status.bat     # 查看状态
│   ├── quick-commit.bat   # 快速提交
│   ├── GIT_USAGE.md       # 使用指南
│   └── SCRIPTS_SUMMARY.md # 详细说明
│
├── linux/                  # Linux 脚本目录
│   ├── git-init.sh        # Git初始化
│   ├── git-pull.sh        # 拉取代码
│   ├── git-push.sh        # 提交代码
│   ├── git-status.sh      # 查看状态
│   ├── quick-commit.sh    # 快速提交
│   ├── deploy.sh          # 一键部署
│   ├── server-status.sh   # 服务状态
│   ├── server-restart.sh  # 重启服务
│   ├── logs.sh            # 查看日志
│   ├── backup.sh          # 数据备份
│   ├── setup.sh           # 设置权限
│   └── README.md          # 使用指南
│
└── .gitignore             # Git忽略规则
```

---

## 🪟 Windows 脚本

### 快速开始

```batch
REM 1. 初始化Git仓库
win\git-init.bat

REM 2. 拉取远程代码
win\git-pull.bat

REM 3. 快速提交
win\quick-commit.bat
```

### 脚本列表

| 脚本 | 功能 |
|------|------|
| `git-init.bat` | 初始化Git仓库并关联远程仓库 |
| `git-pull.bat` | 拉取远程代码 |
| `git-push.bat` | 提交并推送代码 |
| `git-status.bat` | 查看Git状态 |
| `quick-commit.bat` | 快速提交（带类型选择） |

### 详细文档

- [Windows使用指南](win/GIT_USAGE.md)
- [详细说明](win/SCRIPTS_SUMMARY.md)

---

## 🐧 Linux 脚本

### 快速开始

```bash
# 1. 设置脚本权限
chmod +x linux/*.sh
# 或
./linux/setup.sh

# 2. 初始化Git仓库
./linux/git-init.sh

# 3. 部署应用
./linux/deploy.sh

# 4. 快速提交
./linux/quick-commit.sh
```

### 脚本列表

#### Git 操作
| 脚本 | 功能 |
|------|------|
| `git-init.sh` | 初始化Git仓库 |
| `git-pull.sh` | 拉取远程代码 |
| `git-push.sh` | 提交并推送代码 |
| `git-status.sh` | 查看Git状态 |
| `quick-commit.sh` | 快速提交（带类型选择） |

#### 服务器管理
| 脚本 | 功能 |
|------|------|
| `deploy.sh` | 一键部署应用 |
| `server-status.sh` | 查看服务状态 |
| `server-restart.sh` | 重启服务 |
| `logs.sh` | 查看日志 |
| `backup.sh` | 数据备份 |
| `setup.sh` | 设置脚本权限 |

### 详细文档

- [Linux使用指南](linux/README.md)

---

## 🔄 工作流程

### 开发流程（Windows/Linux通用）

```
1. 拉取最新代码
   Windows: win\git-pull.bat
   Linux:   ./linux/git-pull.sh

2. 开发功能...

3. 快速提交
   Windows: win\quick-commit.bat
   Linux:   ./linux/quick-commit.sh
```

### 部署流程（Linux服务器）

```
1. 拉取最新代码
   ./linux/git-pull.sh

2. 部署应用
   ./linux/deploy.sh

3. 查看状态
   ./linux/server-status.sh

4. 查看日志（如需要）
   ./linux/logs.sh
```

---

## 📝 提交信息规范

两套脚本都支持规范化的提交信息格式：

```
<type>: <description>
```

### 提交类型

- **feat**: 新功能
- **fix**: Bug修复
- **docs**: 文档更新
- **style**: 代码格式
- **refactor**: 代码重构
- **test**: 测试相关
- **chore**: 构建/工具

### 示例

```
feat: 添加Excel导入模板生成功能
fix: 修复用户登录失败的问题
docs: 更新部署文档
```

---

## 🔗 仓库信息

- **仓库地址**: https://github.com/DengXin374/cash_gift.git
- **默认分支**: main

---

## ⚙️ 环境要求

### Windows
- Windows 10+
- Git for Windows
- PowerShell 5.0+

### Linux
- Ubuntu 18.04+ 或其他Linux发行版
- Bash 4.0+
- Git
- Docker 20.10+ (用于部署)
- Docker Compose 2.0+ (用于部署)

---

## 🔒 安全说明

### 已排除的敏感文件

`.gitignore` 已配置排除以下文件：

- `.env` - 环境变量
- `*.key`, `*.pem` - 密钥文件
- `venv/`, `node_modules/` - 依赖目录
- `__pycache__/`, `*.pyc` - 缓存文件
- `*.log` - 日志文件

### 提交前检查

- [ ] 代码可以正常运行
- [ ] 没有包含敏感信息（密码、密钥等）
- [ ] 已删除调试代码和注释
- [ ] 提交信息清晰明确

---

## 🆘 故障排查

### Windows

**问题**: 脚本无法运行  
**解决**: 右键点击脚本 → 以管理员身份运行

**问题**: Git命令不存在  
**解决**: 安装 [Git for Windows](https://git-scm.com/download/win)

### Linux

**问题**: 权限被拒绝  
**解决**: 
```bash
chmod +x linux/*.sh
```

**问题**: Docker命令需要sudo  
**解决**:
```bash
sudo usermod -aG docker $USER
# 重新登录
```

---

## 📚 相关文档

- [项目README](README.md)
- [部署指南](DEPLOYMENT.md)
- [Windows脚本详细说明](win/SCRIPTS_SUMMARY.md)
- [Linux脚本使用指南](linux/README.md)

---

## 🤝 贡献

欢迎提交Issue和Pull Request来改进这些脚本！

---

**更新时间**: 2024-11-30  
**维护者**: Cash Gift AI Team
