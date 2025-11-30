/**
 * User store - manages user authentication state
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { post, get } from '@/api/request'

export const useUserStore = defineStore('user', () => {
  // State
  const userInfo = ref(null)
  const accessToken = ref('')
  const refreshToken = ref('')
  
  // Getters
  const isLoggedIn = computed(() => !!accessToken.value)
  const nickname = computed(() => userInfo.value?.nickname || '用户')
  const avatarUrl = computed(() => userInfo.value?.avatar_url || '')
  const createdAt = computed(() => userInfo.value?.created_at || null)
  
  // Actions
  const checkLoginStatus = () => {
    const token = uni.getStorageSync('access_token')
    const refresh = uni.getStorageSync('refresh_token')
    const user = uni.getStorageSync('user_info')
    
    if (token) {
      accessToken.value = token
      refreshToken.value = refresh
      userInfo.value = user
    }
  }
  
  const wechatLogin = async (code) => {
    try {
      const res = await post('/auth/wechat-login', { code })
      
      accessToken.value = res.access_token
      refreshToken.value = res.refresh_token
      userInfo.value = res.user
      
      // Persist to storage
      uni.setStorageSync('access_token', res.access_token)
      uni.setStorageSync('refresh_token', res.refresh_token)
      uni.setStorageSync('user_info', res.user)
      
      return res
    } catch (error) {
      console.error('Login failed:', error)
      throw error
    }
  }
  
  const refreshAccessToken = async () => {
    try {
      const res = await post('/auth/refresh', {
        refresh_token: refreshToken.value
      })
      
      accessToken.value = res.access_token
      uni.setStorageSync('access_token', res.access_token)
      
      return res
    } catch (error) {
      // Refresh failed, need to re-login
      logout()
      throw error
    }
  }
  
  const fetchUserInfo = async () => {
    try {
      const res = await get('/users/me')
      userInfo.value = res
      uni.setStorageSync('user_info', res)
      return res
    } catch (error) {
      console.error('Fetch user info failed:', error)
      throw error
    }
  }
  
  const logout = () => {
    accessToken.value = ''
    refreshToken.value = ''
    userInfo.value = null
    
    uni.removeStorageSync('access_token')
    uni.removeStorageSync('refresh_token')
    uni.removeStorageSync('user_info')
    
    uni.reLaunch({ url: '/pages/login/index' })
  }
  
  return {
    // State
    userInfo,
    accessToken,
    refreshToken,
    // Getters
    isLoggedIn,
    nickname,
    avatarUrl,
    createdAt,
    // Actions
    checkLoginStatus,
    wechatLogin,
    refreshAccessToken,
    fetchUserInfo,
    logout
  }
})
