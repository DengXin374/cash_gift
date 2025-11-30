import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login, logout, getUserInfo } from '@/api/auth'
import type { AdminUser, LoginParams } from '@/types'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('admin_token') || '')
  const userInfo = ref<AdminUser | null>(null)
  
  const isLoggedIn = computed(() => !!token.value)
  const username = computed(() => userInfo.value?.username || '')
  const permissions = computed(() => userInfo.value?.permissions || [])
  
  const setToken = (newToken: string) => {
    token.value = newToken
    localStorage.setItem('admin_token', newToken)
  }
  
  const clearToken = () => {
    token.value = ''
    localStorage.removeItem('admin_token')
  }
  
  const loginAction = async (params: LoginParams) => {
    const res = await login(params)
    setToken(res.access_token)
    await fetchUserInfo()
    return res
  }
  
  const logoutAction = async () => {
    try {
      await logout()
    } finally {
      clearToken()
      userInfo.value = null
    }
  }
  
  const fetchUserInfo = async () => {
    const res = await getUserInfo()
    userInfo.value = res
    return res
  }
  
  const hasPermission = (permission: string) => {
    return permissions.value.includes(permission) || permissions.value.includes('*')
  }
  
  return {
    token,
    userInfo,
    isLoggedIn,
    username,
    permissions,
    setToken,
    clearToken,
    loginAction,
    logoutAction,
    fetchUserInfo,
    hasPermission
  }
})
