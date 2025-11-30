# 礼金记 AI版 - AI-Powered Gift Money Management System

<div align="center">

**不漏记每一笔人情账，一人一账，让礼金往来清清楚楚，人情关系明明白白！**

**仓库地址**: https://github.com/DengXin374/cash_gift.git

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![Vue](https://img.shields.io/badge/Vue-3.4+-brightgreen.svg)](https://vuejs.org/)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)

</div>

---

## 📖 项目简介

「礼金记 AI 版」是一款基于大语言模型的智能礼金管理系统，通过自然语言处理（NLP）技术，为用户提供便捷、智能的礼金管理体验。

### 核心特性

- 🤖 **AI智能录入** - 用一句话描述礼金往来，AI自动解析生成记录
- 📊 **Excel批量导入** - 支持Excel文件批量导入历史数据
- 💬 **智能查询** - 自然语言提问，AI理解意图并生成统计报表
- 📈 **数据统计** - 多维度统计分析，收支趋势一目了然
- 👥 **联系人管理** - 自动创建联系人，追踪人情往来
- 🔐 **数据安全** - 用户数据隔离，支持家庭共享
- 📱 **微信小程序** - 随时随地记录和查询
- 💻 **后台管理** - 完善的运营管理和数据分析

---

## 🏗️ 技术架构

### 技术栈

**前端:**
- 微信小程序: uni-app + Vue 3 + Pinia
- 后台管理: Vue 3 + TypeScript + Element Plus + ECharts

**后端:**
- 框架: Python 3.11 + FastAPI
- 数据库: PostgreSQL 15 + Redis 7
- ORM: SQLAlchemy 2.0 (Async)
- 迁移: Alembic

**AI服务:**
- LLM: KIMI API (Moonshot AI)

**部署:**
- 容器化: Docker + Docker Compose
- 反向代理: Nginx
- 进程管理: Uvicorn

### 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                      客户端层                            │
│  ┌──────────────┐              ┌──────────────┐        │
│  │ 微信小程序    │              │ 后台管理Web   │        │
│  └──────────────┘              └──────────────┘        │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                    Nginx反向代理                         │
└─────────────────────────────────────────────────────────┘
                          │
        ┌─────────────────┴─────────────────┐
        ▼                                   ▼
┌──────────────┐                    ┌──────────────┐
│  FastAPI后端  │◄──────────────────►│  Redis缓存   │
└──────────────┘                    └──────────────┘
        │
        ├──────────► PostgreSQL数据库
        │
        └──────────► KIMI LLM API
```

---

## 📦 Git 和服务器管理脚本

项目提供了两套完整的脚本：

### Windows 脚本 (win/)
- **git-init.bat** - 初始化Git仓库
- **git-pull.bat** - 拉取远程代码
- **git-push.bat** - 提交并推送代码
- **git-status.bat** - 查看Git状态
- **quick-commit.bat** - 快速提交（带类型选择）

### Linux 脚本 (linux/)
**Git操作**:
- git-init.sh, git-pull.sh, git-push.sh, git-status.sh, quick-commit.sh

**服务器管理**:
- deploy.sh (一键部署), server-status.sh (服务状态)
- server-restart.sh (重启服务), logs.sh (查看日志)
- backup.sh (数据备份), setup.sh (设置权限)

详细使用说明请查看:
- [脚本总览](SCRIPTS_README.md)
- [快速参考](QUICK_REFERENCE.md)
- [Windows详细说明](win/SCRIPTS_SUMMARY.md)
- [Linux使用指南](linux/README.md)

## 🚀 快速开始

### 前置要求

- Docker 20.10+
- Docker Compose 2.0+
- 4GB+ RAM
- 20GB+ 磁盘空间

### 🇨🇳 中国大陆加速

项目已优化中国大陆部署，使用国内镜像源，构建速度提升10-20倍！

详见：[DOCKER_MIRROR_CN.md](DOCKER_MIRROR_CN.md)

### 一键部署

```bash
# 1. 克隆项目
git clone <repository-url>
cd cash-gift-ai

# 2. 配置环境变量
cp .env.example .env
nano .env  # 修改必要的配置

# 3. 启动服务
docker-compose up -d

# 4. 初始化数据库
docker-compose exec backend alembic upgrade head
docker-compose exec backend python scripts/init-admin.py

# 5. 访问系统
# 后台管理: http://localhost/admin/
# API文档: http://localhost/api/docs
```

详细部署说明请查看 [DEPLOYMENT.md](DEPLOYMENT.md)

---

## 📱 功能特性

### 用户端（微信小程序）

#### 1. 智能录入
- **自然语言添加**: "昨天给张三结婚随了500元" → 自动解析生成记录
- **Excel导入**: 支持Excel批量导入历史数据
- **手动录入**: 传统表单录入方式

#### 2. 记录管理
- 查看所有礼金记录
- 按姓名、事件类型、收支、日期筛选
- 编辑和删除记录
- 记录详情查看

#### 3. 智能查询
- 自然语言提问: "我去年随出去多少礼金？"
- AI理解意图并生成答案
- 支持追问和上下文对话
- 查看明细数据

#### 4. 数据统计
- 收支总览（总收入、总支出、净余额）
- 月度趋势图表
- 事件类型分布
- Top往来对象排名

#### 5. 联系人管理
- 自动创建联系人
- 查看往来记录和净余额
- 编辑联系人信息
- 合并重复联系人

#### 6. 家庭共享
- 生成邀请码分享给家人
- 查看被分享者的数据（只读）
- 随时撤销共享权限

#### 7. 数据导出
- 导出Excel文件
- 云端自动备份
- 数据安全保障

### 管理端（后台系统）

#### 1. 数据看板
- DAU、MAU、新增用户、留存率
- 用户增长趋势图表
- 功能使用统计

#### 2. 用户管理
- 用户列表查看
- 搜索和筛选（昵称、OpenID、注册日期）
- 禁用/启用用户
- 用户详情查看

#### 3. 权限管理
- 角色列表和编辑
- 权限分配（树形选择器）
- 创建和删除角色
- 超级管理员保护

#### 4. 系统配置
- **AI模型配置**: KIMI API Key、模型选择、超时设置
- **系统设置**: 文件上传限制、分页大小、Token过期时间

---

## 🧪 测试

### 运行测试

```bash
# 进入后端目录
cd backend

# 运行所有测试
python -m pytest tests/ -v

# 运行特定测试
python -m pytest tests/property/test_ai_parser.py -v

# 查看测试覆盖率
python -m pytest tests/ --cov=app --cov-report=html
```

### 测试覆盖

- ✅ 49个属性测试（Property-Based Testing）
- ✅ 22个正确性属性验证
- ✅ 100%测试通过率
- ✅ 使用Hypothesis框架进行属性测试

详细测试报告请查看 [backend/TEST_REPORT_CHECKPOINT_30.md](backend/TEST_REPORT_CHECKPOINT_30.md)

---

## 📚 文档

- [部署指南](DEPLOYMENT.md) - Docker部署完整指南
- [API文档](admin/API_DOCUMENTATION.md) - 后端API接口文档
- [UI设计规范](UI设计规范.md) - 前端设计规范
- [技术架构](技术架构.md) - 系统架构说明
- [需求文档](.kiro/specs/cash-gift-ai/requirements.md) - 功能需求
- [设计文档](.kiro/specs/cash-gift-ai/design.md) - 系统设计
- [任务列表](.kiro/specs/cash-gift-ai/tasks.md) - 开发任务

---

## 🔧 开发

### 后端开发

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -e ".[dev]"

# 运行开发服务器
uvicorn app.main:app --reload

# 运行测试
pytest tests/ -v
```

### 前端开发（管理后台）

```bash
cd admin

# 安装依赖
npm install

# 运行开发服务器
npm run dev

# 构建生产版本
npm run build
```

### 小程序开发

```bash
cd miniprogram

# 安装依赖
npm install

# 运行开发服务器
npm run dev:mp-weixin

# 构建生产版本
npm run build:mp-weixin
```

---

## 🤝 贡献

欢迎贡献代码、报告问题或提出建议！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

---

## 👥 团队

Cash Gift AI Team

---

## 🙏 致谢

- [FastAPI](https://fastapi.tiangolo.com/) - 现代化的Python Web框架
- [Vue.js](https://vuejs.org/) - 渐进式JavaScript框架
- [Element Plus](https://element-plus.org/) - Vue 3组件库
- [ECharts](https://echarts.apache.org/) - 数据可视化库
- [KIMI AI](https://www.moonshot.cn/) - 大语言模型服务
- [uni-app](https://uniapp.dcloud.net.cn/) - 跨平台应用开发框架

---

## 📞 联系我们

- 项目主页: <repository-url>
- 问题反馈: <repository-url>/issues
- 邮箱: support@example.com

---

<div align="center">

**Made with ❤️ by Cash Gift AI Team**

</div>
