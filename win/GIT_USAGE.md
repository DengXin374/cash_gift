# Git 使用指南

## 📦 仓库信息

- **仓库地址**: https://github.com/DengXin374/cash_gift.git
- **默认分支**: main

## 🚀 快速开始

### 首次使用

1. **初始化Git仓库**
   ```bash
   # 双击运行
   git-init.bat
   ```
   这将：
   - 初始化本地Git仓库
   - 添加远程仓库地址
   - 设置默认分支为main

2. **拉取远程代码**（如果远程仓库已有代码）
   ```bash
   # 双击运行
   git-pull.bat
   ```

### 日常使用

#### 提交代码
```bash
# 双击运行
git-push.bat
```
脚本会自动：
1. 添加所有更改到暂存区
2. 提交更改（会提示输入提交信息）
3. 拉取远程更新
4. 推送到远程仓库

#### 拉取代码
```bash
# 双击运行
git-pull.bat
```
从远程仓库拉取最新代码

#### 查看状态
```bash
# 双击运行
git-status.bat
```
查看：
- 当前分支
- 远程仓库
- 本地更改
- 最近提交

## 📝 提交信息规范

建议使用以下格式：

- `feat: 新功能描述` - 新功能
- `fix: 修复问题描述` - Bug修复
- `docs: 文档更新` - 文档更新
- `style: 代码格式调整` - 代码格式
- `refactor: 代码重构` - 重构
- `test: 测试相关` - 测试
- `chore: 构建/工具更新` - 构建工具

示例：
```
feat: 添加Excel导入模板生成功能
fix: 修复OCR识别失败的问题
docs: 更新部署文档
```

## ⚠️ 注意事项

### 敏感信息保护

以下文件已在 `.gitignore` 中排除，不会被提交：
- `.env` - 环境变量配置
- `*.key`, `*.pem` - 密钥文件
- `venv/` - Python虚拟环境
- `node_modules/` - Node.js依赖

### 提交前检查

在提交代码前，请确保：
1. ✅ 代码可以正常运行
2. ✅ 没有包含敏感信息（密码、密钥等）
3. ✅ 已删除调试代码和注释
4. ✅ 提交信息清晰明确

### 冲突解决

如果遇到代码冲突：
1. 脚本会提示冲突信息
2. 手动编辑冲突文件
3. 解决冲突后，再次运行 `git-push.bat`

## 🔧 手动Git命令

如果需要使用原生Git命令：

```bash
# 查看状态
git status

# 添加文件
git add .

# 提交
git commit -m "提交信息"

# 拉取
git pull origin main

# 推送
git push origin main

# 查看日志
git log

# 查看分支
git branch -a

# 切换分支
git checkout <branch-name>

# 创建新分支
git checkout -b <new-branch>
```

## 📖 常见问题

### Q: 首次推送失败？
A: 可能是远程仓库已有代码，先运行 `git-pull.bat` 拉取代码

### Q: 提示权限错误？
A: 需要配置GitHub认证：
```bash
# 配置用户名和邮箱
git config --global user.name "你的用户名"
git config --global user.email "你的邮箱"

# 配置GitHub凭据
git config --global credential.helper store
```

### Q: 如何撤销提交？
A: 使用以下命令：
```bash
# 撤销最后一次提交（保留更改）
git reset --soft HEAD~1

# 撤销最后一次提交（丢弃更改）
git reset --hard HEAD~1
```

### Q: 如何查看某个文件的历史？
A: 使用以下命令：
```bash
git log --follow <文件路径>
```

## 🔗 相关链接

- [Git官方文档](https://git-scm.com/doc)
- [GitHub帮助文档](https://docs.github.com/)
- [Git教程](https://www.liaoxuefeng.com/wiki/896043488029600)

---

**更新时间**: 2024-11-30
