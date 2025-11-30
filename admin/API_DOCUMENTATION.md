# API 配置文档

## 概述

后台管理系统的 API 请求层基于 Axios 封装，提供了统一的请求/响应处理、错误处理和 Token 管理。

## 文件结构

```
admin/src/api/
├── index.ts        # API 模块统一导出
├── request.ts      # Axios 实例和拦截器配置
├── auth.ts         # 认证相关 API
├── users.ts        # 用户管理 API
├── roles.ts        # 角色权限 API
├── config.ts       # 系统配置 API
└── stats.ts        # 统计数据 API
```

## 核心配置

### Axios 实例配置

**文件**: `admin/src/api/request.ts`

```typescript
const instance = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/admin',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})
```

### 环境变量

**开发环境** (`.env.development`):
```
VITE_API_BASE_URL=/api/admin
```

**生产环境** (`.env.production`):
```
VITE_API_BASE_URL=https://api.yourdomain.com/admin
```

## 请求拦截器

### 功能

1. **Token 注入**: 自动从 localStorage 读取 `admin_token` 并添加到请求头
2. **防缓存**: GET 请求自动添加时间戳参数
3. **请求计数**: 跟踪待处理请求数量

### 实现

```typescript
instance.interceptors.request.use(
  (config) => {
    // 添加 Token
    const token = localStorage.getItem('admin_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    
    // 防缓存
    if (config.method === 'get') {
      config.params = {
        ...config.params,
        _t: Date.now()
      }
    }
    
    return config
  }
)
```

## 响应拦截器

### 统一响应格式

```typescript
interface ApiResponse<T = any> {
  code: number      // 0 表示成功
  message: string   // 响应消息
  data: T          // 响应数据
}
```

### 错误处理

| 状态码 | 处理方式 |
|--------|---------|
| 401 | 清除 Token，弹窗提示重新登录 |
| 403 | 提示无权限访问 |
| 404 | 提示资源不存在 |
| 500 | 提示服务器错误 |
| 502 | 提示网关错误 |
| 503 | 提示服务不可用 |
| ECONNABORTED | 提示请求超时 |
| Network Error | 提示网络连接失败 |

### 特殊处理

- **401 未授权**: 显示确认对话框，用户确认后跳转到登录页
- **业务错误** (code !== 0): 显示错误消息并拒绝 Promise

## API 模块

### 1. 认证 API (`auth.ts`)

```typescript
// 登录
login(params: LoginParams): Promise<LoginResponse>

// 登出
logout(): Promise<void>

// 获取用户信息
getUserInfo(): Promise<AdminUser>
```

### 2. 用户管理 API (`users.ts`)

```typescript
// 获取用户列表
getUserList(params: UserListParams): Promise<UserListResponse>

// 获取用户详情
getUserDetail(id: number): Promise<User>

// 更新用户状态
updateUserStatus(id: number, status: number): Promise<void>

// 删除用户
deleteUser(id: number): Promise<void>
```

### 3. 角色权限 API (`roles.ts`)

```typescript
// 获取角色列表
getRoleList(): Promise<RoleListResponse>

// 获取角色详情
getRoleDetail(id: number): Promise<Role>

// 创建角色
createRole(data: Partial<Role>): Promise<Role>

// 更新角色
updateRole(id: number, data: Partial<Role>): Promise<Role>

// 删除角色
deleteRole(id: number): Promise<void>
```

### 4. 系统配置 API (`config.ts`)

```typescript
// 获取配置列表
getConfigList(): Promise<ConfigListResponse>

// 获取指定配置
getConfigByKey(key: string): Promise<SystemConfig>

// 更新配置
updateConfig(key: string, value: string): Promise<SystemConfig>

// 批量更新配置
batchUpdateConfig(configs: Record<string, string>): Promise<void>
```

### 5. 统计数据 API (`stats.ts`)

```typescript
// 获取仪表盘统计
getDashboardStats(): Promise<DashboardStats>

// 获取用户趋势
getUserTrend(days?: number): Promise<UserTrend[]>

// 获取功能使用统计
getFeatureUsage(): Promise<FeatureUsage[]>

// 导出报表
exportReport(type: string, params?: any): Promise<{ download_url: string }>
```

## 使用示例

### 基础用法

```typescript
import { getUserList } from '@/api/users'

// 获取用户列表
const fetchUsers = async () => {
  try {
    const data = await getUserList({
      page: 1,
      page_size: 20,
      keyword: '张三'
    })
    console.log(data.items)
  } catch (error) {
    // 错误已在拦截器中处理
    console.error('Failed to fetch users:', error)
  }
}
```

### 在组件中使用

```vue
<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getUserList } from '@/api/users'
import type { User } from '@/api/users'

const users = ref<User[]>([])
const loading = ref(false)

const loadUsers = async () => {
  loading.value = true
  try {
    const data = await getUserList({ page: 1, page_size: 20 })
    users.value = data.items
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadUsers()
})
</script>
```

### 错误处理

```typescript
import { ElMessage } from 'element-plus'
import { updateUserStatus } from '@/api/users'

const handleStatusChange = async (userId: number, status: number) => {
  try {
    await updateUserStatus(userId, status)
    ElMessage.success('状态更新成功')
  } catch (error) {
    // 错误消息已在拦截器中显示
    // 这里可以做额外的错误处理
    console.error('Status update failed:', error)
  }
}
```

## 工具函数

### 检查待处理请求

```typescript
import { hasPendingRequests } from '@/api/request'

// 检查是否有正在进行的请求
if (hasPendingRequests()) {
  console.log('有请求正在处理中...')
}
```

## 最佳实践

### 1. 类型安全

始终为 API 响应定义 TypeScript 类型：

```typescript
export interface User {
  id: number
  username: string
  // ...
}

export const getUser = (id: number): Promise<User> => {
  return get(`/users/${id}`)
}
```

### 2. 错误处理

在组件中捕获错误，但不需要显示错误消息（已在拦截器中处理）：

```typescript
try {
  await someApiCall()
  // 成功处理
} catch (error) {
  // 记录错误或执行清理操作
  console.error(error)
}
```

### 3. Loading 状态

使用 loading 状态提供用户反馈：

```typescript
const loading = ref(false)

const fetchData = async () => {
  loading.value = true
  try {
    const data = await apiCall()
    // 处理数据
  } finally {
    loading.value = false
  }
}
```

### 4. 请求取消

对于可能被取消的请求，使用 AbortController：

```typescript
const controller = new AbortController()

const fetchData = async () => {
  try {
    const data = await get('/api/data', {}, {
      signal: controller.signal
    })
  } catch (error) {
    if (error.name === 'AbortError') {
      console.log('Request cancelled')
    }
  }
}

// 取消请求
controller.abort()
```

## 代理配置

开发环境下，Vite 会将 `/api` 请求代理到后端服务器：

**文件**: `vite.config.ts`

```typescript
export default defineConfig({
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
```

## 调试技巧

### 1. 查看请求详情

在浏览器开发者工具的 Network 标签中查看：
- 请求 URL
- 请求头（包括 Authorization）
- 请求体
- 响应数据

### 2. 添加请求日志

在拦截器中添加日志：

```typescript
instance.interceptors.request.use((config) => {
  console.log('Request:', config.method?.toUpperCase(), config.url)
  return config
})

instance.interceptors.response.use((response) => {
  console.log('Response:', response.config.url, response.data)
  return response.data
})
```

### 3. 模拟 API 响应

使用 Mock Service Worker (MSW) 或类似工具模拟 API：

```typescript
// 在开发环境中使用
if (import.meta.env.DEV) {
  const { worker } = await import('./mocks/browser')
  worker.start()
}
```

## 安全注意事项

1. **Token 存储**: Token 存储在 localStorage 中，注意 XSS 攻击防护
2. **HTTPS**: 生产环境必须使用 HTTPS
3. **敏感信息**: 不要在请求参数中传递敏感信息
4. **CORS**: 确保后端正确配置 CORS 策略

## 相关文档

- [Axios 官方文档](https://axios-http.com/)
- [Vite 环境变量](https://vitejs.dev/guide/env-and-mode.html)
- [TypeScript 类型定义](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html)
