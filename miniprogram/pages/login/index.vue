<template>
  <view class="login-page">
    <!-- Background decoration -->
    <view class="bg-decoration"></view>
    
    <!-- Logo Section -->
    <view class="logo-section">
      <view class="logo-wrapper">
        <text class="logo-emoji">🎁</text>
      </view>
      <text class="app-name">礼数有数</text>
      <text class="app-slogan">不漏记每一笔人情账，让人情往来清清楚楚</text>
    </view>
    
    <!-- Login Section -->
    <view class="login-section">
      <!-- WeChat Login Button -->
      <button 
        class="btn-wechat" 
        :class="{ 'btn-loading': loading }"
        @click="handleWechatLogin"
        :disabled="loading"
      >
        <view v-if="loading" class="loading-spinner"></view>
        <text v-else class="wechat-emoji">💬</text>
        <text class="btn-text">{{ loading ? '登录中...' : '微信一键登录' }}</text>
      </button>
      
      <!-- Agreement -->
      <view class="agreement" @tap="toggleAgreement">
        <view class="checkbox" :class="{ 'checkbox-checked': agreed }">
          <text v-if="agreed" class="check-icon">✓</text>
        </view>
        <text class="agreement-text">
          我已阅读并同意
          <text class="link" @tap.stop="showPrivacy">《隐私政策》</text>
          和
          <text class="link" @tap.stop="showTerms">《用户协议》</text>
        </text>
      </view>
      
      <!-- Security Tips -->
      <view class="security-tips">
        <text class="security-emoji">🔒</text>
        <text class="security-text">您的数据已加密保护，安全可靠</text>
      </view>
    </view>
    
    <!-- Footer -->
    <view class="footer">
      <text class="footer-text">© 2025 礼数有数</text>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { useUserStore } from '@/store/user'

const userStore = useUserStore()
const loading = ref(false)
const agreed = ref(false)

// 检测是否为开发环境（非真机微信环境）
const isDev = () => {
  // #ifdef H5
  return true
  // #endif
  // #ifdef MP-WEIXIN
  const systemInfo = uni.getSystemInfoSync()
  // Windows/Mac 开发工具环境
  return systemInfo.platform === 'devtools' || 
         systemInfo.platform === 'windows' || 
         systemInfo.platform === 'mac'
  // #endif
  return false
}

const toggleAgreement = () => {
  agreed.value = !agreed.value
}

const handleWechatLogin = async () => {
  if (!agreed.value) {
    uni.showToast({
      title: '请先同意用户协议和隐私政策',
      icon: 'none',
      duration: 2000
    })
    return
  }
  
  if (loading.value) return
  
  loading.value = true
  
  try {
    let code = ''
    
    // 开发环境使用固定的模拟 code，确保每次登录是同一个用户
    if (isDev()) {
      code = 'dev_test_user'
      console.log('开发环境模拟登录，code:', code)
    } else {
      // 真机环境获取微信 code
      const loginRes = await new Promise((resolve, reject) => {
        uni.login({
          provider: 'weixin',
          success: resolve,
          fail: reject
        })
      })
      
      if (!loginRes.code) {
        throw new Error('获取登录凭证失败')
      }
      code = loginRes.code
    }
    
    // Call backend login API
    await userStore.wechatLogin(code)
    
    uni.showToast({
      title: '登录成功',
      icon: 'success',
      duration: 1500
    })
    
    // Navigate to home
    setTimeout(() => {
      uni.switchTab({ url: '/pages/index/index' })
    }, 1500)
    
  } catch (error) {
    console.error('Login error:', error)
    uni.showToast({
      title: error.message || '登录失败，请重试',
      icon: 'none',
      duration: 2000
    })
  } finally {
    loading.value = false
  }
}

const showPrivacy = () => {
  uni.navigateTo({ url: '/pages/webview/index?type=privacy' })
}

const showTerms = () => {
  uni.navigateTo({ url: '/pages/webview/index?type=terms' })
}
</script>

<style lang="scss" scoped>
@import '@/styles/variables.scss';

.login-page {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: $gray-050;
  position: relative;
  overflow: hidden;
}

.bg-decoration {
  position: absolute;
  top: -200rpx;
  left: -100rpx;
  right: -100rpx;
  height: 600rpx;
  background: $brand-gradient;
  border-radius: 0 0 50% 50%;
  transform: scaleX(1.5);
}

.logo-section {
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 180rpx;
  margin-bottom: 80rpx;
}

.logo-wrapper {
  width: 180rpx;
  height: 180rpx;
  background: $white;
  border-radius: 40rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 16rpx 48rpx rgba(216, 50, 44, 0.3);
  margin-bottom: 40rpx;
}

.logo-emoji {
  font-size: 80rpx;
}

.app-name {
  font-size: 56rpx;
  font-weight: $font-weight-bold;
  color: $white;
  margin-bottom: 16rpx;
  letter-spacing: 4rpx;
  text-shadow: 0 4rpx 12rpx rgba(0, 0, 0, 0.2);
}

.app-slogan {
  font-size: $font-body;
  color: $white;
  text-align: center;
  padding: 0 $spacing-xl;
  text-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.15);
  line-height: 1.6;
}

.login-section {
  flex: 1;
  padding: 0 $spacing-page;
  padding-top: 60rpx;
}

.btn-wechat {
  width: 100%;
  height: 100rpx;
  background: #07C160;
  border-radius: $radius-button;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: $spacing-sm;
  margin-bottom: $spacing-xl;
  box-shadow: 0 8rpx 24rpx rgba(7, 193, 96, 0.3);
  transition: all $transition-fast;
  
  &:active:not(.btn-loading) {
    transform: scale(0.98);
    opacity: 0.9;
  }
  
  &.btn-loading {
    opacity: 0.7;
  }
}

.wechat-emoji {
  font-size: 48rpx;
}

.btn-text {
  color: $white;
  font-size: $font-h3;
  font-weight: $font-weight-medium;
}

.loading-spinner {
  width: 40rpx;
  height: 40rpx;
  border: 4rpx solid rgba(255, 255, 255, 0.3);
  border-top-color: $white;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.agreement {
  display: flex;
  align-items: flex-start;
  justify-content: center;
  gap: $spacing-sm;
  margin-bottom: $spacing-xl;
}

.checkbox {
  width: 36rpx;
  height: 36rpx;
  border: 2rpx solid $gray-300;
  border-radius: 8rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 4rpx;
  transition: all $transition-fast;
  
  &-checked {
    background: $brand-red;
    border-color: $brand-red;
  }
}

.check-icon {
  color: $white;
  font-size: 24rpx;
  font-weight: $font-weight-bold;
}

.agreement-text {
  font-size: $font-caption;
  color: $gray-600;
  line-height: 1.8;
}

.link {
  color: $brand-red;
}

.security-tips {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: $spacing-xs;
  padding: $spacing-md;
  background: rgba($success-green, 0.1);
  border-radius: $radius-md;
}

.security-emoji {
  font-size: 32rpx;
}

.security-text {
  font-size: $font-caption;
  color: $success-green;
}

.footer {
  padding: $spacing-xl;
  text-align: center;
}

.footer-text {
  font-size: $font-caption;
  color: $gray-500;
}
</style>
