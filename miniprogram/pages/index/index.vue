<template>
  <view class="page">
    <!-- Welcome Header -->
    <view class="welcome-section">
      <view class="welcome-left">
        <text class="welcome-text">{{ greeting }}，{{ nickname }}</text>
        <text class="welcome-hint" v-if="!hasRecords">今天还没记礼金哦～</text>
      </view>
      <view class="avatar" @click="goToProfile">
        <image v-if="avatarUrl" :src="avatarUrl" mode="aspectFill" class="avatar-img" />
        <text v-else class="avatar-text">{{ nickname.charAt(0) }}</text>
      </view>
    </view>
    
    <!-- Stats Card -->
    <view class="stats-card">
      <view class="stats-header">
        <view class="stats-tabs">
          <text 
            class="stats-tab" 
            :class="{ active: statsPeriod === 'year' }"
            @click="switchPeriod('year')"
          >本年</text>
          <text 
            class="stats-tab" 
            :class="{ active: statsPeriod === 'month' }"
            @click="switchPeriod('month')"
          >本月</text>
        </view>
      </view>
      <view class="stats-row">
        <view class="stat-item">
          <text class="stat-label">收入</text>
          <text class="stat-value">+{{ formatAmount(stats.income) }}</text>
        </view>
        <view class="stat-divider"></view>
        <view class="stat-item">
          <text class="stat-label">支出</text>
          <text class="stat-value">-{{ formatAmount(stats.expense) }}</text>
        </view>
        <view class="stat-divider"></view>
        <view class="stat-item">
          <text class="stat-label">净差</text>
          <text class="stat-value" :class="stats.balance >= 0 ? 'positive' : 'negative'">
            {{ stats.balance >= 0 ? '+' : '' }}{{ formatAmount(stats.balance) }}
          </text>
        </view>
      </view>
      <view class="stats-count">
        <text>共 {{ stats.count }} 笔记录</text>
      </view>
    </view>
    
    <!-- Quick Actions -->
    <view class="quick-actions">
      <button class="btn-add" @click="goToAdd">
        <text class="btn-emoji">✏️</text>
        <text class="btn-text">记一笔</text>
      </button>
      <view class="action-grid">
        <view class="action-item" @click="goToImport">
          <view class="action-icon-wrapper">
            <text class="action-emoji">📊</text>
          </view>
          <text class="action-text">导入Excel</text>
        </view>
        <view class="action-item" @click="goToQuery">
          <view class="action-icon-wrapper">
            <text class="action-emoji">🤖</text>
          </view>
          <text class="action-text">智能查询</text>
        </view>
      </view>
    </view>
    
    <!-- Recent Records -->
    <view class="recent-section">
      <view class="section-header">
        <text class="section-title">最近记录</text>
        <view class="section-more" @click="goToRecords" v-if="recentRecords.length > 0">
          <text>查看全部</text>
          <text class="arrow">›</text>
        </view>
      </view>
      
      <!-- Loading State -->
      <view v-if="loading" class="loading-state">
        <GLoading text="加载中..." />
      </view>
      
      <!-- Records List -->
      <view v-else-if="recentRecords.length > 0" class="record-list">
        <RecordCard 
          v-for="record in recentRecords" 
          :key="record.id" 
          :record="record"
          @click="goToDetail(record.id)"
        />
      </view>
      
      <!-- Empty State -->
      <view v-else class="empty-state">
        <view class="empty-icon">📝</view>
        <text class="empty-title">还没有记录</text>
        <text class="empty-text">先记下第一笔礼金吧</text>
        <button class="empty-btn" @click="goToAdd">立即记录</button>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { onShow, onPullDownRefresh, onReachBottom } from '@dcloudio/uni-app'
import { useUserStore } from '@/store/user'
import { useStatsStore } from '@/store/stats'
import { useRecordsStore } from '@/store/records'
import RecordCard from '@/components/RecordCard.vue'
import GLoading from '@/components/GLoading.vue'

const userStore = useUserStore()
const statsStore = useStatsStore()
const recordsStore = useRecordsStore()

const loading = ref(false)
const statsPeriod = ref('year')

// Computed
const nickname = computed(() => userStore.nickname || '用户')
const avatarUrl = computed(() => userStore.avatarUrl)
const hasRecords = computed(() => recordsStore.records.length > 0)
const recentRecords = computed(() => recordsStore.recentRecords)

const stats = computed(() => ({
  income: statsStore.totalIncome || 0,
  expense: statsStore.totalExpense || 0,
  balance: statsStore.netBalance || 0,
  count: statsStore.recordCount || 0
}))

const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour < 6) return '夜深了'
  if (hour < 9) return '早上好'
  if (hour < 12) return '上午好'
  if (hour < 14) return '中午好'
  if (hour < 18) return '下午好'
  return '晚上好'
})

// Methods
const getDisplayUnit = () => {
  return uni.getStorageSync('display_unit') || '元'
}

const formatAmount = (amount) => {
  const unit = getDisplayUnit()
  const absAmount = Math.abs(amount || 0)
  
  if (unit === '万元') {
    return (absAmount / 10000).toFixed(2) + '万'
  } else if (unit === '千元') {
    return (absAmount / 1000).toFixed(2) + '千'
  }
  
  // 默认元，自动简化大数字
  if (absAmount >= 10000) {
    return (absAmount / 10000).toFixed(1) + '万'
  }
  return absAmount.toLocaleString()
}

const switchPeriod = async (period) => {
  statsPeriod.value = period
  await statsStore.fetchSummary(period)
}

const fetchData = async () => {
  loading.value = true
  try {
    await Promise.all([
      statsStore.fetchSummary(statsPeriod.value),
      recordsStore.fetchRecords(true)
    ])
  } catch (error) {
    console.error('Fetch data failed:', error)
  } finally {
    loading.value = false
  }
}

// Navigation
const goToProfile = () => uni.switchTab({ url: '/pages/profile/index' })
const goToAdd = () => uni.navigateTo({ url: '/pages/records/add' })
const goToImport = () => uni.navigateTo({ url: '/pages/import/index' })
const goToQuery = () => uni.navigateTo({ url: '/pages/query/index' })
const goToRecords = () => uni.switchTab({ url: '/pages/records/index' })
const goToDetail = (id) => uni.navigateTo({ url: `/pages/records/detail?id=${id}` })

// Lifecycle
onMounted(() => {
  // 检查登录状态，未登录则跳转登录页
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/index' })
    return
  }
  fetchData()
})

// 页面显示时刷新数据
onShow(() => {
  // 检查登录状态
  const token = uni.getStorageSync('access_token')
  if (!token) {
    uni.reLaunch({ url: '/pages/login/index' })
    return
  }
  
  // 刷新数据
  fetchData()
})

// Pull down refresh
onPullDownRefresh(async () => {
  await fetchData()
  uni.stopPullDownRefresh()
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

// Welcome Section
.welcome-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: $spacing-lg;
}

.welcome-left {
  display: flex;
  flex-direction: column;
}

.welcome-text {
  font-size: $font-h2;
  font-weight: $font-weight-semibold;
  color: $gray-900;
  margin-bottom: $spacing-xs;
}

.welcome-hint {
  font-size: $font-caption;
  color: $gray-500;
}

.avatar {
  width: 80rpx;
  height: 80rpx;
  border-radius: 50%;
  background: $brand-gradient;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.avatar-img {
  width: 100%;
  height: 100%;
}

.avatar-text {
  font-size: $font-h3;
  font-weight: $font-weight-medium;
  color: $white;
}

// Stats Card
.stats-card {
  background: $brand-gradient;
  border-radius: $radius-card;
  padding: $spacing-lg;
  margin-bottom: $spacing-lg;
  box-shadow: 0 8rpx 32rpx rgba(216, 50, 44, 0.25);
}

.stats-header {
  margin-bottom: $spacing-lg;
}

.stats-tabs {
  display: flex;
  gap: $spacing-md;
}

.stats-tab {
  font-size: $font-caption;
  color: rgba(255, 255, 255, 0.85);
  padding: $spacing-xs $spacing-md;
  border-radius: $radius-button;
  transition: all $transition-fast;
  
  &.active {
    background: rgba(255, 255, 255, 0.25);
    color: $white;
    font-weight: $font-weight-medium;
  }
}

.stats-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.stat-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stat-divider {
  width: 2rpx;
  height: 60rpx;
  background: rgba(255, 255, 255, 0.2);
}

.stat-label {
  font-size: $font-caption;
  color: rgba(255, 255, 255, 0.9);
  margin-bottom: $spacing-xs;
}

.stat-value {
  font-size: $font-amount;
  font-weight: $font-weight-bold;
  color: $white;
  
  &.positive {
    color: #90EE90;
  }
  
  &.negative {
    color: #FFB6C1;
  }
}

.stats-count {
  margin-top: $spacing-md;
  text-align: center;
  font-size: $font-caption;
  color: rgba(255, 255, 255, 0.85);
}

// Quick Actions
.quick-actions {
  margin-bottom: $spacing-lg;
}

.btn-add {
  width: 100%;
  height: 100rpx;
  background: $brand-red;
  border-radius: $radius-button;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: $spacing-sm;
  margin-bottom: $spacing-md;
  box-shadow: $shadow-button;
  
  &:active {
    opacity: 0.9;
    transform: scale(0.99);
  }
}

.btn-emoji {
  font-size: 40rpx;
}

.btn-text {
  font-size: $font-h3;
  font-weight: $font-weight-medium;
  color: $white;
}

.action-grid {
  display: flex;
  gap: $spacing-md;
}

.action-item {
  flex: 1;
  background: $white;
  border-radius: $radius-card;
  padding: $spacing-md;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: $spacing-sm;
  box-shadow: $shadow-card;
  
  &:active {
    background: $gray-050;
  }
}

.action-icon-wrapper {
  width: 72rpx;
  height: 72rpx;
  background: rgba($brand-red, 0.1);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.action-emoji {
  font-size: 40rpx;
}

.action-text {
  font-size: $font-caption;
  color: $gray-700;
}

// Recent Section
.recent-section {
  background: $white;
  border-radius: $radius-card;
  padding: $spacing-lg;
  box-shadow: $shadow-card;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: $spacing-md;
}

.section-title {
  font-size: $font-h3;
  font-weight: $font-weight-medium;
  color: $gray-900;
}

.section-more {
  display: flex;
  align-items: center;
  gap: $spacing-xs;
  font-size: $font-caption;
  color: $gray-500;
  
  .arrow {
    font-size: $font-body;
  }
}

.loading-state {
  padding: $spacing-xl 0;
}

.record-list {
  margin: 0 (-$spacing-lg);
  
  :deep(.record-card) {
    margin: 0;
    border-radius: 0;
    box-shadow: none;
    border-bottom: 2rpx solid $gray-100;
    
    &:last-child {
      border-bottom: none;
    }
  }
}

// Empty State
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: $spacing-xl 0;
}

.empty-icon {
  font-size: 100rpx;
  margin-bottom: $spacing-md;
}

.empty-title {
  font-size: $font-h3;
  font-weight: $font-weight-medium;
  color: $gray-700;
  margin-bottom: $spacing-xs;
}

.empty-text {
  font-size: $font-body;
  color: $gray-500;
  margin-bottom: $spacing-lg;
}

.empty-btn {
  background: $brand-red;
  color: $white;
  font-size: $font-body;
  padding: $spacing-sm $spacing-xl;
  border-radius: $radius-button;
  
  &:active {
    opacity: 0.9;
  }
}
</style>
