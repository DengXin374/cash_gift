import { createRouter, createWebHistory, RouteRecordRaw } from 'vue-router'
import { useUserStore } from '@/store/user'
import { ElMessage } from 'element-plus'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/index.vue'),
    meta: { 
      requiresAuth: false,
      title: '登录'
    }
  },
  {
    path: '/',
    component: () => import('@/views/layout/index.vue'),
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/index.vue'),
        meta: { 
          title: '数据看板', 
          icon: 'DataBoard',
          requiresAuth: true
        }
      },
      {
        path: 'users',
        name: 'Users',
        component: () => import('@/views/users/index.vue'),
        meta: { 
          title: '用户管理', 
          icon: 'User',
          requiresAuth: true,
          permission: 'user:view'
        }
      },
      {
        path: 'roles',
        name: 'Roles',
        component: () => import('@/views/roles/index.vue'),
        meta: { 
          title: '权限管理', 
          icon: 'Lock',
          requiresAuth: true,
          permission: 'role:view'
        }
      },
      {
        path: 'config',
        name: 'Config',
        component: () => import('@/views/config/index.vue'),
        meta: { 
          title: '系统配置', 
          icon: 'Setting',
          requiresAuth: true,
          permission: 'config:view'
        }
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/dashboard'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// White list - routes that don't require authentication
const whiteList = ['/login']

// Navigation guard
router.beforeEach(async (to, from, next) => {
  const userStore = useUserStore()
  
  // Set page title
  document.title = to.meta.title 
    ? `${to.meta.title} - 礼金记 AI版 管理后台` 
    : '礼金记 AI版 管理后台'
  
  // Check if user is logged in
  if (userStore.isLoggedIn) {
    if (to.path === '/login') {
      // If already logged in, redirect to dashboard
      next({ path: '/' })
    } else {
      // Check if user info is loaded
      if (!userStore.userInfo) {
        try {
          await userStore.fetchUserInfo()
          next()
        } catch (error) {
          // Failed to get user info, clear token and redirect to login
          userStore.clearToken()
          ElMessage.error('获取用户信息失败，请重新登录')
          next({ path: '/login', query: { redirect: to.fullPath } })
        }
      } else {
        // Check permission if route requires specific permission
        if (to.meta.permission && typeof to.meta.permission === 'string') {
          if (userStore.hasPermission(to.meta.permission)) {
            next()
          } else {
            ElMessage.error('您没有权限访问该页面')
            next({ path: from.path || '/' })
          }
        } else {
          next()
        }
      }
    }
  } else {
    // Not logged in
    if (whiteList.includes(to.path)) {
      // In white list, go directly
      next()
    } else {
      // Redirect to login page
      next({ path: '/login', query: { redirect: to.fullPath } })
    }
  }
})

export default router
