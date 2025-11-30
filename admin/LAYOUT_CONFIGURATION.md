# 后台管理系统 - 路由与布局配置说明

## 任务完成情况

✅ **任务 28.1: 配置路由和布局** - 已完成

本任务已完成以下三个子任务：
1. ✅ 配置 Vue Router 路由
2. ✅ 实现左侧侧边栏 + 顶部导航 + 内容区卡片布局
3. ✅ 配置后台配色（Brand Red + Gray 为主）

## 实现内容

### 1. Vue Router 路由配置

**文件**: `admin/src/router/index.ts`

#### 路由结构

```
/login              # 登录页面（无需认证）
/                   # 主布局容器（需要认证）
  ├─ /dashboard     # 数据看板
  ├─ /users         # 用户管理（需要 user:view 权限）
  ├─ /roles         # 权限管理（需要 role:view 权限）
  └─ /config        # 系统配置（需要 config:view 权限）
```

#### 核心功能

1. **认证守卫**
   - 未登录用户自动重定向到登录页
   - 已登录用户访问登录页自动跳转到首页
   - 保存重定向路径，登录后返回原页面

2. **权限验证**
   - 支持路由级别的权限控制
   - 通过 `meta.permission` 字段定义所需权限
   - 无权限用户显示错误提示并阻止访问

3. **用户信息加载**
   - 首次访问自动获取用户信息
   - 获取失败自动清除 Token 并重定向到登录页

4. **页面标题管理**
   - 根据路由 meta 自动设置页面标题
   - 格式: `{页面标题} - 礼金记 AI版 管理后台`

#### 路由元信息定义

```typescript
meta: {
  title: string           // 页面标题，用于面包屑和浏览器标题
  icon: string            // 菜单图标名称（Element Plus Icons）
  requiresAuth: boolean   // 是否需要登录认证
  permission?: string     // 所需权限标识（可选）
}
```

### 2. 布局系统实现

**文件**: `admin/src/views/layout/index.vue`

#### 布局结构

采用经典的三栏布局：

```
┌─────────────────────────────────────────┐
│  Sidebar  │  Header (Breadcrumb + User) │
│           ├─────────────────────────────┤
│  Menu     │                             │
│  Items    │     Main Content Area       │
│           │     (Router View)           │
│           │                             │
└─────────────────────────────────────────┘
```

#### 侧边栏 (Sidebar)

**特性**:
- 深色背景 (`--gray-900`)
- 可折叠设计（220px ↔ 64px）
- 平滑过渡动画（0.28s ease）
- Logo 区域带品牌金色图标
- 菜单项圆角卡片样式
- 激活状态使用品牌红色高亮

**菜单项**:
- 数据看板 (DataBoard 图标)
- 用户管理 (User 图标)
- 权限管理 (Lock 图标)
- 系统配置 (Setting 图标)

#### 顶部导航 (Header)

**左侧区域**:
- 折叠按钮：切换侧边栏展开/收起
- 面包屑导航：显示当前页面路径

**右侧区域**:
- 用户头像（品牌红色背景）
- 用户名称
- 下拉菜单：
  - 个人信息
  - 退出登录

#### 内容区域 (Main)

**特性**:
- 浅灰色背景 (`--gray-050`)
- 20px 内边距
- 自动滚动
- 页面切换动画（fade-transform）

### 3. 配色系统

**文件**: `admin/src/styles/index.scss`

#### 品牌色配置

```scss
/* 主品牌色 */
--brand-red: #D8322C;      // 礼金红
--brand-gold: #F5A623;     // 金色（Logo、重要标识）

/* 功能色 */
--success-green: #16A085;  // 成功状态
--warning-orange: #F39C12; // 警告状态
--error-red: #E53935;      // 错误状态

/* 灰阶系统 */
--gray-900: #1F2933;       // 侧边栏背景、主标题
--gray-800: #323F4B;       // 二级标题
--gray-700: #3E4C59;       // 三级文本
--gray-600: #52606D;       // 辅助文字
--gray-500: #7B8794;       // 占位符
--gray-300: #CBD2D9;       // 边框
--gray-200: #E4E7EB;       // 输入框边框
--gray-100: #E4E7EB;       // 卡片背景
--gray-050: #F5F7FA;       // 页面背景
```

#### Element Plus 主题覆盖

- 主色调设置为品牌红色
- 按钮、链接、分页等组件统一使用品牌色
- 激活状态使用品牌红色高亮

#### 通用样式类

1. **内容卡片** (`.content-card`)
   - 白色背景，8px 圆角
   - 轻微阴影效果
   - 标准 24px 内边距

2. **统计卡片** (`.stat-card`)
   - 用于展示关键指标
   - 悬停时阴影加深
   - 支持趋势显示（上升/下降）

3. **筛选栏** (`.filter-bar`)
   - 白色背景卡片
   - 用于放置搜索和筛选表单

4. **状态徽章** (`.status-badge`)
   - 圆角胶囊样式
   - 三种状态：active（绿）、inactive（红）、pending（橙）

5. **空状态** (`.empty-state`)
   - 居中显示
   - 图标 + 文字说明

## 设计规范遵循

### 符合 UI 设计规范要求

✅ **配色**: 使用 Brand Red (#D8322C) + Gray 为主色调
✅ **布局**: 左侧侧边栏 + 顶部导航 + 内容区卡片
✅ **字体**: 使用系统字体栈（PingFang SC / Microsoft YaHei）
✅ **间距**: 遵循 8pt 基准间距系统
✅ **圆角**: 卡片 8px，按钮 24px
✅ **阴影**: 统一使用轻微阴影效果

### 符合需求 12.3

✅ **管理员认证**: 路由守卫实现认证检查
✅ **权限控制**: 支持路由级别权限验证
✅ **用户信息管理**: 集成 userStore 状态管理

## 技术实现亮点

### 1. 类型安全

- 完整的 TypeScript 类型定义
- 路由元信息类型化
- Store 状态类型化

### 2. 用户体验

- 平滑的页面切换动画
- 侧边栏折叠动画
- 悬停反馈效果
- 面包屑导航

### 3. 安全性

- 多层认证守卫
- 权限细粒度控制
- Token 失效自动处理
- 防止未授权访问

### 4. 可维护性

- 模块化路由配置
- 统一的样式变量
- 可复用的样式类
- 清晰的代码结构

## 使用示例

### 添加新路由

```typescript
// 在 router/index.ts 的 children 数组中添加
{
  path: 'new-page',
  name: 'NewPage',
  component: () => import('@/views/new-page/index.vue'),
  meta: { 
    title: '新页面', 
    icon: 'Document',
    requiresAuth: true,
    permission: 'page:view'  // 可选
  }
}
```

### 使用内容卡片

```vue
<template>
  <div class="content-card">
    <div class="card-header">
      <div class="card-title">卡片标题</div>
      <div class="action-buttons">
        <el-button type="primary">新增</el-button>
      </div>
    </div>
    
    <!-- 卡片内容 -->
    <el-table :data="tableData">
      <!-- 表格列 -->
    </el-table>
  </div>
</template>
```

### 权限检查

```vue
<script setup lang="ts">
import { useUserStore } from '@/store/user'

const userStore = useUserStore()

// 检查是否有特定权限
if (userStore.hasPermission('user:delete')) {
  // 显示删除按钮
}
</script>
```

## 后续开发建议

1. **页面开发**: 基于此布局开发具体功能页面
2. **组件封装**: 将常用布局模式封装为可复用组件
3. **响应式**: 添加移动端适配（如需要）
4. **主题切换**: 可扩展支持暗色主题
5. **国际化**: 可集成 vue-i18n 支持多语言

## 验证清单

- [x] 路由配置完整且类型安全
- [x] 布局结构符合设计规范
- [x] 配色系统使用 Brand Red + Gray
- [x] 侧边栏可折叠且动画流畅
- [x] 顶部导航包含面包屑和用户信息
- [x] 认证守卫正常工作
- [x] 权限验证机制完善
- [x] 页面标题自动设置
- [x] 样式变量统一管理
- [x] TypeScript 无编译错误

## 相关文件

- `admin/src/router/index.ts` - 路由配置
- `admin/src/views/layout/index.vue` - 布局组件
- `admin/src/styles/index.scss` - 全局样式
- `admin/src/store/user.ts` - 用户状态管理
- `admin/README.md` - 项目文档

---

**任务状态**: ✅ 已完成
**验证状态**: ✅ TypeScript 编译通过
**符合需求**: ✅ Requirements 12.3, UI设计规范
