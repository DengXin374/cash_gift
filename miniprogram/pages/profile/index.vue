<template>
  <view class="page">
    <!-- User Info -->
    <view class="user-card">
      <view v-if="avatarUrl" class="avatar-wrapper">
        <image class="avatar" :src="avatarUrl" mode="aspectFill" />
      </view>
      <view v-else class="avatar-placeholder">
        <text class="avatar-text">{{ nickname.charAt(0) }}</text>
      </view>
      <view class="user-info">
        <text class="nickname">{{ nickname }}</text>
        <text class="user-tip">✓ 已安全保存到云端，可随时在任意手机恢复</text>
      </view>
    </view>
    
    <!-- Quick Stats -->
    <view class="stats-grid">
      <view class="stat-card">
        <text class="stat-value">{{ recordCount }}</text>
        <text class="stat-label">记录数</text>
      </view>
      <view class="stat-card">
        <text class="stat-value">{{ contactCount }}</text>
        <text class="stat-label">联系人</text>
      </view>
      <view class="stat-card">
        <text class="stat-value">{{ daysSinceJoin }}</text>
        <text class="stat-label">使用天数</text>
      </view>
    </view>
    
    <!-- Data Management -->
    <view class="section-title">数据管理</view>
    <view class="menu-section">
      <view class="menu-item" @click="goToContacts">
        <view class="menu-left">
          <text class="menu-icon">👥</text>
          <text class="menu-text">联系人管理</text>
        </view>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="goToShare">
        <view class="menu-left">
          <text class="menu-icon">👨‍👩‍👧‍👦</text>
          <text class="menu-text">家庭共享</text>
        </view>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="exportData">
        <view class="menu-left">
          <text class="menu-icon">📊</text>
          <text class="menu-text">导出Excel</text>
        </view>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="backupData">
        <view class="menu-left">
          <text class="menu-icon">☁️</text>
          <text class="menu-text">手动备份</text>
        </view>
        <view class="menu-badge">
          <text class="badge-text">自动</text>
        </view>
      </view>
    </view>
    
    <!-- Settings -->
    <view class="section-title">个性化设置</view>
    <view class="menu-section">
      <picker mode="selector" :range="displayUnits" :value="currentUnitIndex" @change="changeDisplayUnit">
        <view class="menu-item">
          <view class="menu-left">
            <text class="menu-icon">💰</text>
            <text class="menu-text">显示单位</text>
          </view>
          <view class="menu-value">
            <text>{{ displayUnits[currentUnitIndex] }}</text>
            <text class="menu-arrow">›</text>
          </view>
        </view>
      </picker>
    </view>
    
    <!-- Security & Privacy -->
    <view class="section-title">安全与隐私</view>
    <view class="menu-section">
      <view class="menu-item" @click="showDataSecurity">
        <view class="menu-left">
          <text class="menu-icon">🔒</text>
          <text class="menu-text">数据加密说明</text>
        </view>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="showPrivacy">
        <view class="menu-left">
          <text class="menu-icon">📋</text>
          <text class="menu-text">隐私政策</text>
        </view>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="showAbout">
        <view class="menu-left">
          <text class="menu-icon">ℹ️</text>
          <text class="menu-text">关于我们</text>
        </view>
        <text class="menu-arrow">›</text>
      </view>
    </view>
    
    <!-- Logout -->
    <view class="logout-section">
      <button class="btn-logout" @click="handleLogout">退出登录</button>
    </view>
    
    <!-- Version Info -->
    <view class="version-info">
      <text class="version-text">礼数有数 v0.1.0</text>
    </view>
  </view>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { useUserStore } from '@/store/user'
import { useStatsStore } from '@/store/stats'
import { useContactsStore } from '@/store/contacts'
import { post } from '@/api/request'

const userStore = useUserStore()
const statsStore = useStatsStore()
const contactsStore = useContactsStore()

const displayUnits = ['元', '千元', '万元']
const currentUnitIndex = ref(0)

// Computed
const nickname = computed(() => userStore.nickname || '用户')
const avatarUrl = computed(() => userStore.avatarUrl)
const recordCount = computed(() => statsStore.recordCount || 0)
const contactCount = computed(() => contactsStore.contacts?.length || 0)

const daysSinceJoin = computed(() => {
  if (!userStore.createdAt) return 0
  const joinDate = new Date(userStore.createdAt)
  const today = new Date()
  const diffTime = Math.abs(today - joinDate)
  const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24))
  return diffDays
})

// Methods
const goToContacts = () => uni.navigateTo({ url: '/pages/contacts/index' })
const goToShare = () => uni.navigateTo({ url: '/pages/share/index' })

const changeDisplayUnit = (e) => {
  currentUnitIndex.value = e.detail.value
  uni.setStorageSync('display_unit', displayUnits[e.detail.value])
  uni.showToast({
    title: `已切换到${displayUnits[e.detail.value]}`,
    icon: 'success'
  })
}

const exportData = async () => {
  uni.showLoading({ title: '导出中...', mask: true })
  
  try {
    const res = await post('/import-export/export', {}, { showLoading: false })
    
    uni.hideLoading()
    
    if (res.success && res.download_url) {
      uni.showModal({
        title: '导出成功',
        content: `已导出 ${res.record_count} 条记录\n\n文件有效期：24小时\n是否立即下载？`,
        confirmText: '下载',
        success: (result) => {
          if (result.confirm) {
            // Download file
            uni.downloadFile({
              url: res.download_url,
              success: (downloadRes) => {
                if (downloadRes.statusCode === 200) {
                  // #ifdef MP-WEIXIN
                  uni.openDocument({
                    filePath: downloadRes.tempFilePath,
                    fileType: 'xlsx',
                    showMenu: true,
                    success: () => {
                      uni.showToast({
                        title: '文件已打开',
                        icon: 'success'
                      })
                    }
                  })
                  // #endif
                  
                  // #ifndef MP-WEIXIN
                  uni.showToast({
                    title: '下载成功',
                    icon: 'success'
                  })
                  // #endif
                }
              },
              fail: () => {
                uni.showToast({
                  title: '下载失败',
                  icon: 'none'
                })
              }
            })
          }
        }
      })
    } else {
      throw new Error(res.message || '导出失败')
    }
  } catch (error) {
    uni.hideLoading()
    console.error('Export failed:', error)
    uni.showToast({
      title: error.message || '导出失败',
      icon: 'none'
    })
  }
}

const backupData = () => {
  uni.showModal({
    title: '数据备份',
    content: '您的数据已实时自动备份到云端，无需手动操作。\n\n每次添加、修改或删除记录时，系统都会自动同步到服务器。',
    confirmText: '我知道了',
    showCancel: false
  })
}

const showDataSecurity = () => {
  uni.showModal({
    title: '数据加密说明',
    content: '🔒 数据传输加密\n所有数据传输使用HTTPS加密协议\n\n🔐 数据存储加密\n服务器端数据采用AES-256加密存储\n\n👤 数据隔离\n每个用户的数据完全隔离，他人无法访问\n\n☁️ 云端备份\n数据实时同步到云端，可随时恢复',
    confirmText: '我知道了',
    showCancel: false
  })
}

const showPrivacy = () => {
  uni.showModal({
    title: '隐私政策',
    content: '我们重视您的隐私：\n\n• 仅收集必要的用户信息\n• 不会向第三方出售您的数据\n• 您可以随时导出或删除数据\n• 数据传输和存储均加密处理\n\n详细隐私政策请访问官网查看。',
    confirmText: '我知道了',
    showCancel: false
  })
}

const showAbout = () => {
  uni.showModal({
    title: '关于礼数有数',
    content: '版本：v0.1.0\n\n不漏记每一笔人情账，一人一账，让礼金往来清清楚楚，人情关系明明白白！\n\n核心功能：\n• AI智能录入\n• Excel批量导入\n• 智能查询分析\n• 家庭数据共享',
    confirmText: '我知道了',
    showCancel: false
  })
}

const handleLogout = () => {
  uni.showModal({
    title: '确认退出',
    content: '退出后数据仍保存在云端，下次登录可继续使用',
    confirmText: '退出',
    confirmColor: '#E53935',
    success: (res) => {
      if (res.confirm) {
        userStore.logout()
        uni.reLaunch({
          url: '/pages/login/index'
        })
      }
    }
  })
}

// Lifecycle
onMounted(() => {
  // 检查登录状态
  const token = uni.getStorageSync('access_token')
  if (!token) {
    uni.reLaunch({ url: '/pages/login/index' })
    return
  }
  
  // Load saved display unit preference
  const savedUnit = uni.getStorageSync('display_unit')
  if (savedUnit) {
    const index = displayUnits.indexOf(savedUnit)
    if (index >= 0) {
      currentUnitIndex.value = index
    }
  }
  
  // Fetch stats if not loaded
  if (!statsStore.recordCount) {
    statsStore.fetchSummary('all')
  }
  
  // Fetch contacts if not loaded
  if (!contactsStore.contacts || contactsStore.contacts.length === 0) {
    contactsStore.fetchContacts()
  }
})

// 页面显示时刷新数据
onShow(() => {
  // 检查登录状态
  const token = uni.getStorageSync('access_token')
  if (!token) {
    uni.reLaunch({ url: '/pages/login/index' })
    return
  }
  
  // 刷新统计数据和联系人数据
  statsStore.fetchSummary('all')
  contactsStore.fetchContacts()
})
</script>

<style lang="scss" scoped>
@import '@/styles/variables.scss';

.page {
  min-height: 100vh;
  background: $gray-050;
  padding: $spacing-page;
  padding-bottom: calc(#{$height-tabbar} + #{$spacing-page} + env(safe-area-inset-bottom));
}

// User Card
.user-card {
  @include card-style;
  display: flex;
  align-items: center;
  margin-bottom: $spacing-lg;
}

.avatar-wrapper {
  width: 120rpx;
  height: 120rpx;
  margin-right: $spacing-lg;
}

.avatar {
  width: 120rpx;
  height: 120rpx;
  border-radius: 50%;
  background: $gray-100;
}

.avatar-placeholder {
  width: 120rpx;
  height: 120rpx;
  border-radius: 50%;
  margin-right: $spacing-lg;
  background: $brand-gradient;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-text {
  font-size: 48rpx;
  font-weight: $font-weight-bold;
  color: $white;
}

.user-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: $spacing-xs;
}

.nickname {
  font-size: $font-h2;
  font-weight: $font-weight-semibold;
  color: $gray-900;
}

.user-tip {
  font-size: $font-caption;
  color: $success-green;
  line-height: 1.4;
}

// Stats Grid
.stats-grid {
  display: flex;
  gap: $spacing-md;
  margin-bottom: $spacing-lg;
}

.stat-card {
  flex: 1;
  @include card-style;
  @include flex-center;
  flex-direction: column;
  padding: $spacing-lg;
  gap: $spacing-xs;
}

.stat-value {
  font-size: $font-amount;
  font-weight: $font-weight-bold;
  color: $brand-red;
}

.stat-label {
  font-size: $font-caption;
  color: $gray-600;
}

// Section Title
.section-title {
  font-size: $font-caption;
  color: $gray-500;
  margin-bottom: $spacing-sm;
  padding: 0 $spacing-xs;
}

// Menu Section
.menu-section {
  @include card-style;
  padding: 0;
  margin-bottom: $spacing-lg;
  overflow: hidden;
}

.menu-item {
  @include flex-between;
  padding: $spacing-lg $spacing-card-h;
  border-bottom: 2rpx solid $gray-100;
  
  &:last-child {
    border-bottom: none;
  }
  
  &:active {
    background: $gray-050;
  }
}

.menu-left {
  display: flex;
  align-items: center;
  gap: $spacing-md;
}

.menu-icon {
  font-size: $font-h2;
}

.menu-text {
  font-size: $font-body;
  color: $gray-800;
}

.menu-value {
  display: flex;
  align-items: center;
  gap: $spacing-sm;
  font-size: $font-body;
  color: $gray-600;
}

.menu-badge {
  padding: 4rpx $spacing-sm;
  background: rgba($success-green, 0.1);
  border-radius: $radius-sm;
}

.badge-text {
  font-size: $font-caption;
  color: $success-green;
}

.menu-arrow {
  font-size: $font-h2;
  color: $gray-300;
}

// Logout Section
.logout-section {
  margin-top: $spacing-xl;
  display: flex;
  align-items: center;
  justify-content: center;
}

.btn-logout {
  width: 100%;
  height: $height-button;
  background: $white;
  color: $error-red;
  border-radius: $radius-button;
  font-size: $font-body;
  font-weight: $font-weight-medium;
  box-shadow: $shadow-card;
  display: flex;
  align-items: center;
  justify-content: center;
  line-height: 1;
  
  &:active {
    opacity: 0.85;
  }
}

// Version Info
.version-info {
  @include flex-center;
  margin-top: $spacing-xl;
  padding: $spacing-lg 0;
}

.version-text {
  font-size: $font-caption;
  color: $gray-400;
}
</style>
