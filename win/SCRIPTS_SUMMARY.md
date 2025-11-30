# Git 脚本使用总结

## 📋 已创建的脚本

### 1. git-init.bat - Git初始化脚本
**功能**: 初始化本地Git仓库并关联远程仓库

**使用场景**: 首次使用或重新配置远程仓库

**执行步骤**:
1. 初始化Git仓库
2. 添加远程仓库 (https://github.com/DengXin374/cash_gift.git)
3. 设置默认分支为main
4. 获取远程仓库信息
5. 设置上游分支

**使用方法**: 双击运行 `git-init.bat`

---

### 2. git-pull.bat - 代码拉取脚本
**功能**: 从远程仓库拉取最新代码

**使用场景**: 
- 获取团队成员的最新提交
- 同步远程仓库的更新

**执行步骤**:
1. 显示当前分支和状态
2. 获取远程更新
3. 拉取并合并代码

**使用方法**: 双击运行 `git-pull.bat`

---

### 3. git-push.bat - 代码提交脚本
**功能**: 提交本地更改并推送到远程仓库

**使用场景**: 
- 完成功能开发后提交代码
- 修复Bug后提交

**执行步骤**:
1. 添加所有更改到暂存区
2. 提交更改（需要输入提交信息）
3. 拉取远程更新（使用rebase）
4. 推送到远程仓库

**使用方法**: 双击运行 `git-push.bat`

**提示**: 会提示输入提交信息，直接回车使用默认信息

---

### 4. git-status.bat - 状态查看脚本
**功能**: 查看Git仓库状态

**显示信息**:
- 当前分支
- 远程仓库地址
- 本地更改
- 最近5次提交

**使用方法**: 双击运行 `git-status.bat`

---

### 5. quick-commit.bat - 快速提交脚本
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

**使用方法**: 双击运行 `quick-commit.bat`，按提示选择类型并输入描述

---

## 🔄 工作流程

### 首次使用流程

```
1. git-init.bat      → 初始化仓库
2. git-pull.bat      → 拉取远程代码（如果有）
3. 开始开发...
4. quick-commit.bat  → 提交代码
```

### 日常开发流程

```
1. git-pull.bat      → 拉取最新代码
2. 开发功能...
3. git-status.bat    → 查看更改（可选）
4. quick-commit.bat  → 提交代码
```

### 多人协作流程

```
开始工作前:
  git-pull.bat       → 拉取团队最新代码

开发过程中:
  定期运行 git-pull.bat 保持同步

完成功能后:
  quick-commit.bat   → 提交自己的代码
```

---

## 📝 提交信息规范

### 格式
```
<type>: <description>
```

### 类型说明
- **feat**: 新功能
  - 示例: `feat: 添加Excel导入模板生成功能`
  
- **fix**: Bug修复
  - 示例: `fix: 修复OCR识别失败的问题`
  
- **docs**: 文档更新
  - 示例: `docs: 更新部署文档`
  
- **style**: 代码格式调整
  - 示例: `style: 统一代码缩进格式`
  
- **refactor**: 代码重构
  - 示例: `refactor: 重构用户认证模块`
  
- **test**: 测试相关
  - 示例: `test: 添加Excel导入单元测试`
  
- **chore**: 构建/工具更新
  - 示例: `chore: 更新依赖包版本`

---

## ⚠️ 注意事项

### 1. 敏感信息保护
以下文件已在 `.gitignore` 中排除：
- `.env` - 环境变量
- `*.key`, `*.pem` - 密钥文件
- `venv/`, `node_modules/` - 依赖目录
- `__pycache__/`, `*.pyc` - Python缓存

### 2. 提交前检查清单
- [ ] 代码可以正常运行
- [ ] 没有包含敏感信息
- [ ] 已删除调试代码
- [ ] 提交信息清晰明确
- [ ] 已测试主要功能

### 3. 冲突处理
如果遇到代码冲突：
1. 脚本会提示冲突信息
2. 手动编辑冲突文件，查找 `<<<<<<<`, `=======`, `>>>>>>>` 标记
3. 解决冲突后保存文件
4. 再次运行提交脚本

### 4. 首次推送
如果是首次推送到空仓库，可能需要：
```bash
git push -u origin main
```

---

## 🔧 高级用法

### 查看提交历史
```bash
git log --oneline --graph --all
```

### 撤销提交
```bash
# 撤销最后一次提交（保留更改）
git reset --soft HEAD~1

# 撤销最后一次提交（丢弃更改）
git reset --hard HEAD~1
```

### 查看文件历史
```bash
git log --follow <文件路径>
```

### 分支操作
```bash
# 创建新分支
git checkout -b feature/new-feature

# 切换分支
git checkout main

# 合并分支
git merge feature/new-feature
```

---

## 🆘 常见问题

### Q1: 提示"Permission denied"
**A**: 需要配置GitHub认证
```bash
git config --global user.name "你的用户名"
git config --global user.email "你的邮箱"
git config --global credential.helper store
```

### Q2: 推送失败
**A**: 可能原因：
1. 远程仓库有新提交 → 先运行 `git-pull.bat`
2. 网络问题 → 检查网络连接
3. 权限问题 → 检查GitHub账号权限

### Q3: 如何忽略某个文件
**A**: 编辑 `.gitignore` 文件，添加文件路径

### Q4: 误提交了敏感信息
**A**: 
1. 立即从远程仓库删除
2. 修改敏感信息（如密码）
3. 使用 `git filter-branch` 清理历史

---

## 📚 相关文档

- [GIT_USAGE.md](GIT_USAGE.md) - 详细使用指南
- [README.md](README.md) - 项目说明
- [DEPLOYMENT.md](DEPLOYMENT.md) - 部署指南

---

**创建时间**: 2024-11-30  
**仓库地址**: https://github.com/DengXin374/cash_gift.git
