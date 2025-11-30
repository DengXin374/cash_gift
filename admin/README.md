# 礼金记 AI版 - 管理后台

## 项目概述

基于 Vue 3 + TypeScript + Element Plus 的后台管理系统，用于管理礼金记 AI 版的用户、权限和系统配置。

## 技术栈

- **框架**: Vue 3.4 + TypeScript
- **UI 组件库**: Element Plus 2.4
- **状态管理**: Pinia
- **路由**: Vue Router 4
- **构建工具**: Vite 5
- **样式**: SCSS

## 项目结构

```
admin/
├── src/
│   ├── api/           # API 接口
│   ├── components/    # 公共组件
│   ├── router/        # 路由配置
│   ├── store/         # 状态管理
│   ├── styles/        # 全局样式
│   ├── types/         # TypeScript 类型定义
│   ├── views/         # 页面组件
│   │   ├── layout/    # 布局组件
│   │   ├── login/     # 登录页
│   │   ├── dashboard/ # 数据看板
│   │   ├── users/     # 用户管理
│   │   ├── roles/     # 权限管理
│   │   └── config/    # 系统配置
│   ├── App.vue
│   └── main.ts
├── index.html
├── package.json
├── tsconfig.json
└── vite.config.ts
```

## 设计规范

### 配色体系

- **品牌色**: `#D8322C` (Brand Red)
- **辅助色**: `#F5A623` (Brand Gold)
- **功能色**:
  - 成功: `#16A085`
  - 警告: `#F39C12`
  - 错误: `#E53935`
- **灰阶**: `#1F2933` ~ `#F5F7FA`

### 布局结构

采用经典的左侧边栏 + 顶部导航 + 内容区布局：

- **侧边栏**: 深色背景 (`--gray-900`)，宽度 220px (展开) / 64px (收起)
- **顶部导航**: 白色背景，包含面包屑导航和用户信息
- **内容区**: 浅灰背景 (`--gray-050`)，卡片式内容展示

## 路由配置

### 路由结构

```typescript
/login              # 登录页 (无需认证)
/                   # 布局容器 (需要认证)
  /dashboard        # 数据看板
  /users            # 用户管理 (需要 user:view 权限)
  /roles            # 权限管理 (需要 role:view 权限)
  /config           # 系统配置 (需要 config:view 权限)
```

### 路由元信息

```typescript
meta: {
  title: string           // 页面标题
  icon: string            // 菜单图标
  requiresAuth: boolean   // 是否需要认证
  permission?: string     // 所需权限
}
```

### 导航守卫

路由守卫实现了以下功能：

1. **认证检查**: 未登录用户重定向到登录页
2. **用户信息加载**: 自动获取用户信息
3. **权限验证**: 检查用户是否有访问权限
4. **页面标题**: 自动设置页面标题

## 开发指南

### 安装依赖

```bash
npm install
```

### 启动开发服务器

```bash
npm run dev
```

访问 http://localhost:3000

### 构建生产版本

```bash
npm run build
```

### 类型检查

```bash
npm run type-check
```

## 组件使用

### 内容卡片

```vue
<div class="content-card">
  <div class="card-header">
    <div class="card-title">卡片标题</div>
    <div class="action-buttons">
      <el-button type="primary">操作按钮</el-button>
    </div>
  </div>
  <!-- 卡片内容 -->
</div>
```

### 统计卡片

```vue
<div class="stat-card">
  <div class="stat-title">总用户数</div>
  <div class="stat-value">1,234</div>
  <div class="stat-trend up">+12.5%</div>
</div>
```

### 状态徽章

```vue
<span class="status-badge active">正常</span>
<span class="status-badge inactive">禁用</span>
<span class="status-badge pending">待审核</span>
```

## API 代理配置

开发环境下，所有 `/api` 请求会被代理到 `http://localhost:8000`

```typescript
// vite.config.ts
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true
    }
  }
}
```

## 状态管理

使用 Pinia 进行状态管理，主要 Store：

- **userStore**: 用户认证和信息管理
  - `token`: JWT Token
  - `userInfo`: 用户信息
  - `isLoggedIn`: 登录状态
  - `permissions`: 用户权限列表
  - `loginAction()`: 登录
  - `logoutAction()`: 登出
  - `hasPermission()`: 权限检查

## 注意事项

1. 所有需要认证的页面必须在路由 meta 中设置 `requiresAuth: true`
2. 需要特定权限的页面应设置 `permission` 字段
3. 使用 Brand Red (`#D8322C`) 作为主色调
4. 遵循 8pt 间距系统
5. 卡片圆角统一使用 8px
6. 按钮圆角使用 24px (pill 形状)

## 相关文档

- [Vue 3 文档](https://cn.vuejs.org/)
- [Element Plus 文档](https://element-plus.org/zh-CN/)
- [Pinia 文档](https://pinia.vuejs.org/zh/)
- [Vue Router 文档](https://router.vuejs.org/zh/)
