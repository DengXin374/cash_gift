# 功能对齐文档

## 产品核心定位
**礼数有数** - 基于AI的智能礼金管理助手

核心价值：**不漏记每一笔人情账，一人一账，让礼金往来清清楚楚，人情关系明明白白！**

---

## 功能模块对齐表

### 1. 核心功能：AI智能交互

| 功能场景 | 需求文档 | 后端实现 | 前端实现 | 状态 |
|---------|---------|---------|---------|------|
| **场景一：自然语言添加记录** | ✓ 2.1.1 | ✓ `/ai/parse-text` | ✓ `pages/records/add.vue` | ✅ 已实现 |
| **场景二：智能查询** | ✓ 2.1.2 | ✓ `/ai/query` | ✓ `pages/query/index.vue` | ✅ 已实现 |

### 2. 辅助功能：记录管理

| 功能场景 | 需求文档 | 后端实现 | 前端实现 | 状态 |
|---------|---------|---------|---------|------|
| **场景三：Excel导入** | ✓ 2.2.1 | ✓ `/import-export/import` | ✓ `pages/import/index.vue` | ✅ 已实现 |
| **场景四：记录列表管理** | ✓ 2.2.2 | ✓ `/ledger/records` | ✓ `pages/records/index.vue` | ✅ 已实现 |
| **记录详情** | ✓ 2.2.2 | ✓ `/ledger/records/{id}` | ✓ `pages/records/detail.vue` | ✅ 已实现 |
| **数据导出** | ✓ 2.2.1 | ✓ `/import-export/export` | ✓ `pages/profile/index.vue` | ✅ 已实现 |

### 3. 用户功能

| 功能 | 需求文档 | 后端实现 | 前端实现 | 状态 |
|------|---------|---------|---------|------|
| **微信OAuth登录** | ✓ 3.3.1 | ✓ `/auth/wechat-login` | ✓ `pages/login/index.vue` | ✅ 已实现 |
| **用户信息管理** | ✓ 3.3.2 | ✓ `/users/me` | ✓ `pages/profile/index.vue` | ✅ 已实现 |
| **联系人管理** | ✓ 文档提及 | ✓ `/contacts` | ✓ `pages/contacts/index.vue` | ✅ 已实现 |
| **家庭共享** | ✓ 文档提及 | ✓ `/share` | ✓ `pages/share/index.vue` | ✅ 已实现 |

### 4. 统计功能

| 功能 | 需求文档 | 后端实现 | 前端实现 | 状态 |
|------|---------|---------|---------|------|
| **收支总览** | ✓ 2.1.3 | ✓ `/stats/summary` | ✓ 首页展示 | ✅ 已实现 |
| **独立统计页** | ❌ 非核心 | ✓ 后端支持 | ❌ 已删除 | ⚠️ 已移除 |

---

## 小程序页面结构

### TabBar 页面（3个）

1. **首页** (`pages/index/index.vue`)
   - 欢迎语 + 用户信息
   - 收支统计卡片（本年/本月切换）
   - 快速入口（记一笔、扫描礼簿、导入Excel、智能查询）
   - 最近记录列表

2. **记录** (`pages/records/index.vue`)
   - 搜索 + 筛选
   - 记录列表（按日期分组）
   - 滑动删除
   - FAB 添加按钮

3. **我的** (`pages/profile/index.vue`)
   - 用户信息
   - 快速统计（记录数、联系人、使用天数）
   - 数据管理（联系人、共享、导出、备份）
   - 个性化设置（显示单位）
   - 安全与隐私
   - 退出登录

### 功能页面

4. **登录** (`pages/login/index.vue`)
5. **添加记录** (`pages/records/add.vue`) - AI自然语言输入
6. **记录详情** (`pages/records/detail.vue`)
7. **导入Excel** (`pages/import/index.vue`)
8. **智能查询** (`pages/query/index.vue`) - AI对话
10. **联系人** (`pages/contacts/index.vue`)
11. **联系人详情** (`pages/contacts/detail.vue`)
12. **家庭共享** (`pages/share/index.vue`)

---

## 后端API路由

### 认证模块 (`/auth`)
- `POST /auth/wechat-login` - 微信登录
- `POST /auth/refresh` - 刷新token
- `GET /users/me` - 获取当前用户信息

### 礼金记录模块 (`/ledger`)
- `GET /ledger/records` - 获取记录列表（分页、筛选）
- `POST /ledger/records` - 创建记录
- `GET /ledger/records/{id}` - 获取记录详情
- `PUT /ledger/records/{id}` - 更新记录
- `DELETE /ledger/records/{id}` - 删除记录

### AI模块 (`/ai`)
- `POST /ai/parse-text` - 自然语言解析
- `POST /ai/query` - 智能查询

### 导入导出模块 (`/import-export`)
- `POST /import-export/import` - Excel导入
- `POST /import-export/export` - 数据导出

### 联系人模块 (`/contacts`)
- `GET /contacts` - 获取联系人列表
- `POST /contacts` - 创建联系人
- `GET /contacts/{id}` - 获取联系人详情
- `PUT /contacts/{id}` - 更新联系人
- `DELETE /contacts/{id}` - 删除联系人
- `POST /contacts/merge` - 合并联系人

### 统计模块 (`/stats`)
- `GET /stats/summary` - 收支总览（供首页使用）
- `GET /stats/monthly-trend` - 月度趋势（保留，供未来使用）
- `GET /stats/event-distribution` - 事件分布（保留，供未来使用）
- `GET /stats/top-contacts` - Top联系人（保留，供未来使用）

### 共享模块 (`/share`)
- `POST /share/invite` - 生成邀请码
- `POST /share/accept` - 接受邀请
- `GET /share/relations` - 获取共享关系
- `DELETE /share/revoke/{id}` - 撤销共享

---

## 核心技术栈

### 前端
- **框架**: uni-app (Vue 3)
- **状态管理**: Pinia
- **UI**: 自定义组件库
- **平台**: 微信小程序

### 后端
- **框架**: FastAPI (Python)
- **ORM**: SQLAlchemy
- **数据库**: PostgreSQL
- **缓存**: Redis
- **AI**: KIMI API (Moonshot)

---

## 数据模型

### 核心表

1. **users** - 用户表
   - id, openid, unionid, nickname, avatar_url, mobile, status
   - created_at, updated_at

2. **ledger_records** - 礼金记录表
   - id, user_id, contact_id, direction, amount, event_type, event_date
   - channel, remark, created_at, updated_at

3. **contacts** - 联系人表
   - id, user_id, name, relation_type, phone, note
   - created_at, updated_at

4. **share_relations** - 共享关系表
   - id, owner_id, shared_with_id, invitation_code, status
   - expires_at, created_at

---

## 已删除的功能

### 统计页面
- **原因**: 独立统计页面不是核心需求，首页已提供基础统计
- **影响**: 
  - ✅ 简化了导航结构（3个Tab更清晰）
  - ✅ 减少了维护成本
  - ✅ 首页统计卡片已满足基本需求
- **保留**: 
  - ✓ stats store（供首页使用）
  - ✓ 后端统计API（供未来扩展）

---

## 开发环境配置

### 当前配置
- **DEBUG**: True（开发模式）
- **数据库**: PostgreSQL @ 1.15.215.105:5432/app_db
- **Redis**: 1.15.215.105:6379/0
- **固定dev用户**: `dev_test_user`（确保数据持久化）

### AI配置
- **KIMI API Key**: 已配置
- **KIMI Base URL**: https://api.moonshot.cn/v1

---

## 下一步优化建议

1. **首页增强**
   - 添加月度趋势小图表
   - 添加Top往来对象快速查看

2. **智能查询优化**
   - 优化Prompt，提高解析准确率
   - 添加常见问题快捷入口

3. **数据可视化**
   - 在联系人详情页添加往来趋势图
   - 在首页添加事件分布饼图

4. **性能优化**
   - 实现数据缓存策略
   - 优化数据查询和统计

---

**更新时间**: 2025-11-30
**版本**: v0.1.0
