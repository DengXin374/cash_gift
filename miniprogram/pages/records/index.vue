<template>
  <view class="page">
    <!-- Search & Filter Bar -->
    <view class="search-section">
      <view class="search-bar">
        <text class="search-icon">🔍</text>
        <input 
          class="search-input" 
          v-model="searchText" 
          placeholder="搜索姓名或备注"
          @confirm="handleSearch"
          @input="debounceSearch"
        />
        <view v-if="searchText" class="clear-btn" @click="clearSearch">
          <text>×</text>
        </view>
      </view>
      <view class="filter-btn" :class="{ active: hasActiveFilters }" @click="showFilterPopup = true">
        <text class="filter-icon">⚙️</text>
        <text>筛选</text>
        <view v-if="hasActiveFilters" class="filter-badge"></view>
      </view>
    </view>
    
    <!-- Active Filters Display -->
    <view v-if="hasActiveFilters" class="active-filters">
      <view v-if="filters.direction !== null" class="filter-tag" @click="clearFilter('direction')">
        <text>{{ filters.direction === 1 ? '收入' : '支出' }}</text>
        <text class="tag-close">×</text>
      </view>
      <view v-if="filters.event_type" class="filter-tag" @click="clearFilter('event_type')">
        <text>{{ filters.event_type }}</text>
        <text class="tag-close">×</text>
      </view>
      <view v-if="filters.start_date || filters.end_date" class="filter-tag" @click="clearFilter('date')">
        <text>{{ formatDateRange }}</text>
        <text class="tag-close">×</text>
      </view>
      <view class="clear-all" @click="clearAllFilters">
        <text>清除全部</text>
      </view>
    </view>
    
    <!-- Record List -->
    <scroll-view 
      scroll-y 
      class="record-list"
      @scrolltolower="loadMore"
      refresher-enabled
      @refresherrefresh="onRefresh"
      :refresher-triggered="refreshing"
    >
      <!-- Records grouped by date -->
      <view v-for="(group, date) in groupedRecords" :key="date" class="date-group">
        <view class="date-header">
          <text class="date-text">{{ formatGroupDate(date) }}</text>
          <text class="date-summary">
            收入 +{{ formatAmount(group.income) }} / 支出 -{{ formatAmount(group.expense) }}
          </text>
        </view>
        <view class="group-records">
          <RecordCard 
            v-for="record in group.records" 
            :key="record.id" 
            :record="record"
            @click="goToDetail(record.id)"
            @delete="handleDeleteRecord"
          />
        </view>
      </view>
      
      <!-- Loading State -->
      <view v-if="loading" class="loading-state">
        <GLoading text="加载中..." />
      </view>
      
      <!-- Load More -->
      <view v-if="!loading && hasMore && records.length > 0" class="load-more" @click="loadMore">
        <text>加载更多</text>
      </view>
      
      <!-- No More -->
      <view v-if="!loading && !hasMore && records.length > 0" class="no-more">
        <text>没有更多了</text>
      </view>
      
      <!-- Empty State -->
      <view v-if="!loading && records.length === 0" class="empty-state">
        <view class="empty-icon">📋</view>
        <text class="empty-title">{{ hasActiveFilters ? '没有找到匹配的记录' : '还没有记录' }}</text>
        <text class="empty-text">{{ hasActiveFilters ? '试试调整筛选条件' : '点击下方按钮添加第一笔' }}</text>
        <GButton v-if="!hasActiveFilters" type="primary" @click="goToAdd">记一笔</GButton>
      </view>
    </scroll-view>
    
    <!-- FAB Add Button -->
    <view class="fab" @click="goToAdd">
      <text class="fab-icon">+</text>
    </view>
    
    <!-- Filter Popup -->
    <view v-if="showFilterPopup" class="filter-popup">
      <view class="popup-mask" @click="showFilterPopup = false"></view>
      <view class="popup-content">
        <view class="popup-header">
          <text class="popup-title">筛选</text>
          <text class="popup-close" @click="showFilterPopup = false">×</text>
        </view>
        
        <view class="popup-body">
          <!-- Direction Filter -->
          <view class="filter-group">
            <text class="filter-label">收支类型</text>
            <view class="filter-options">
              <view 
                class="filter-option" 
                :class="{ active: tempFilters.direction === null }"
                @click="tempFilters.direction = null"
              >全部</view>
              <view 
                class="filter-option" 
                :class="{ active: tempFilters.direction === 1 }"
                @click="tempFilters.direction = 1"
              >收入</view>
              <view 
                class="filter-option" 
                :class="{ active: tempFilters.direction === -1 }"
                @click="tempFilters.direction = -1"
              >支出</view>
            </view>
          </view>
          
          <!-- Event Type Filter -->
          <view class="filter-group">
            <text class="filter-label">事件类型</text>
            <view class="filter-options wrap">
              <view 
                class="filter-option" 
                :class="{ active: tempFilters.event_type === '' }"
                @click="tempFilters.event_type = ''"
              >全部</view>
              <view 
                v-for="type in eventTypes" 
                :key="type"
                class="filter-option" 
                :class="{ active: tempFilters.event_type === type }"
                @click="tempFilters.event_type = type"
              >{{ type }}</view>
            </view>
          </view>
          
          <!-- Date Range Filter -->
          <view class="filter-group">
            <text class="filter-label">日期范围</text>
            <view class="date-inputs">
              <picker mode="date" :value="tempFilters.start_date" @change="e => tempFilters.start_date = e.detail.value">
                <view class="date-input">
                  <text>{{ tempFilters.start_date || '开始日期' }}</text>
                </view>
              </picker>
              <text class="date-separator">至</text>
              <picker mode="date" :value="tempFilters.end_date" @change="e => tempFilters.end_date = e.detail.value">
                <view class="date-input">
                  <text>{{ tempFilters.end_date || '结束日期' }}</text>
                </view>
              </picker>
            </view>
          </view>
        </view>
        
        <view class="popup-footer">
          <GButton type="secondary" @click="resetFilters">重置</GButton>
          <GButton type="primary" @click="applyFilters">确定</GButton>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed, onMounted, reactive } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { useRecordsStore } from '@/store/records'
import RecordCard from '@/components/RecordCard.vue'
import GLoading from '@/components/GLoading.vue'
import GButton from '@/components/GButton.vue'

const recordsStore = useRecordsStore()

const loading = ref(false)
const refreshing = ref(false)
const searchText = ref('')
const showFilterPopup = ref(false)
let searchTimer = null

const eventTypes = ['结婚', '满月', '生日', '乔迁', '丧事', '升学', '其他']

const filters = reactive({
  direction: null,
  event_type: '',
  start_date: '',
  end_date: ''
})

const tempFilters = reactive({
  direction: null,
  event_type: '',
  start_date: '',
  end_date: ''
})

// Computed
const records = computed(() => recordsStore.records)
const hasMore = computed(() => recordsStore.hasMore)

const hasActiveFilters = computed(() => {
  return filters.direction !== null || 
         filters.event_type || 
         filters.start_date || 
         filters.end_date
})

const formatDateRange = computed(() => {
  if (filters.start_date && filters.end_date) {
    return `${filters.start_date} ~ ${filters.end_date}`
  }
  if (filters.start_date) return `${filters.start_date} 起`
  if (filters.end_date) return `至 ${filters.end_date}`
  return ''
})

const groupedRecords = computed(() => {
  const groups = {}
  records.value.forEach(record => {
    const date = record.event_date
    if (!groups[date]) {
      groups[date] = { records: [], income: 0, expense: 0 }
    }
    groups[date].records.push(record)
    if (record.direction === 1) {
      groups[date].income += parseFloat(record.amount)
    } else {
      groups[date].expense += parseFloat(record.amount)
    }
  })
  return groups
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
  return absAmount.toLocaleString()
}

const formatGroupDate = (dateStr) => {
  const date = new Date(dateStr)
  const today = new Date()
  const yesterday = new Date(today)
  yesterday.setDate(yesterday.getDate() - 1)
  
  if (dateStr === today.toISOString().split('T')[0]) return '今天'
  if (dateStr === yesterday.toISOString().split('T')[0]) return '昨天'
  
  const month = date.getMonth() + 1
  const day = date.getDate()
  const year = date.getFullYear()
  
  if (year === today.getFullYear()) {
    return `${month}月${day}日`
  }
  return `${year}年${month}月${day}日`
}

const fetchRecords = async (reset = false) => {
  if (loading.value) return
  
  loading.value = true
  
  try {
    recordsStore.setFilters({
      contact_name: searchText.value || null,
      direction: filters.direction,
      event_type: filters.event_type || null,
      start_date: filters.start_date || null,
      end_date: filters.end_date || null
    })
    
    await recordsStore.fetchRecords(reset)
  } catch (error) {
    console.error('Fetch records failed:', error)
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
    refreshing.value = false
  }
}

const debounceSearch = () => {
  if (searchTimer) clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    fetchRecords(true)
  }, 500)
}

const handleSearch = () => {
  if (searchTimer) clearTimeout(searchTimer)
  fetchRecords(true)
}

const clearSearch = () => {
  searchText.value = ''
  fetchRecords(true)
}

const loadMore = () => {
  if (!loading.value && hasMore.value) {
    fetchRecords(false)
  }
}

const onRefresh = () => {
  refreshing.value = true
  fetchRecords(true)
}

const clearFilter = (type) => {
  if (type === 'direction') filters.direction = null
  if (type === 'event_type') filters.event_type = ''
  if (type === 'date') {
    filters.start_date = ''
    filters.end_date = ''
  }
  fetchRecords(true)
}

const clearAllFilters = () => {
  filters.direction = null
  filters.event_type = ''
  filters.start_date = ''
  filters.end_date = ''
  fetchRecords(true)
}

const resetFilters = () => {
  tempFilters.direction = null
  tempFilters.event_type = ''
  tempFilters.start_date = ''
  tempFilters.end_date = ''
}

const applyFilters = () => {
  Object.assign(filters, tempFilters)
  showFilterPopup.value = false
  fetchRecords(true)
}

const goToDetail = (id) => {
  uni.navigateTo({ url: `/pages/records/detail?id=${id}` })
}

const goToAdd = () => {
  uni.navigateTo({ url: '/pages/records/add' })
}

const handleDeleteRecord = async (id) => {
  try {
    await recordsStore.deleteRecord(id)
    uni.showToast({ title: '删除成功', icon: 'success' })
  } catch (error) {
    console.error('Delete record failed:', error)
    uni.showToast({ title: '删除失败', icon: 'none' })
  }
}

// Lifecycle
onMounted(() => {
  // 检查登录状态
  const token = uni.getStorageSync('access_token')
  if (!token) {
    uni.reLaunch({ url: '/pages/login/index' })
    return
  }
  
  Object.assign(tempFilters, filters)
  fetchRecords(true)
})

onShow(() => {
  // 检查登录状态
  const token = uni.getStorageSync('access_token')
  if (!token) {
    uni.reLaunch({ url: '/pages/login/index' })
    return
  }
  
  // Refresh when returning to this page
  fetchRecords(true)
})
</script>

<style lang="scss" scoped>
@import '@/styles/variables.scss';

.page {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: $gray-050;
}

// Search Section
.search-section {
  display: flex;
  padding: $spacing-md $spacing-page;
  background: $white;
  gap: $spacing-sm;
  border-bottom: 2rpx solid $gray-100;
}

.search-bar {
  flex: 1;
  display: flex;
  align-items: center;
  height: 72rpx;
  background: $gray-050;
  border-radius: $radius-input;
  padding: 0 $spacing-md;
}

.search-icon {
  font-size: 28rpx;
  margin-right: 8rpx;
  margin-right: $spacing-sm;
  opacity: 0.5;
}

.search-input {
  flex: 1;
  height: 100%;
  font-size: $font-body;
  color: $gray-900;
}

.clear-btn {
  width: 40rpx;
  height: 40rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  color: $gray-500;
  font-size: 32rpx;
}

.filter-btn {
  display: flex;
  align-items: center;
  gap: $spacing-xs;
  height: 72rpx;
  padding: 0 $spacing-md;
  background: $gray-050;
  border-radius: $radius-input;
  color: $gray-700;
  font-size: $font-caption;
  position: relative;
  
  &.active {
    background: rgba($brand-red, 0.1);
    color: $brand-red;
  }
}

.filter-icon {
  font-size: 24rpx;
  margin-right: 4rpx;
}

.filter-badge {
  position: absolute;
  top: 12rpx;
  right: 12rpx;
  width: 12rpx;
  height: 12rpx;
  background: $brand-red;
  border-radius: 50%;
}

// Active Filters
.active-filters {
  display: flex;
  flex-wrap: wrap;
  gap: $spacing-sm;
  padding: $spacing-sm $spacing-page;
  background: $white;
  border-bottom: 2rpx solid $gray-100;
}

.filter-tag {
  display: flex;
  align-items: center;
  gap: $spacing-xs;
  padding: $spacing-xs $spacing-sm;
  background: rgba($brand-red, 0.1);
  border-radius: $radius-tag;
  font-size: $font-caption;
  color: $brand-red;
}

.tag-close {
  font-size: 24rpx;
}

.clear-all {
  padding: $spacing-xs $spacing-sm;
  font-size: $font-caption;
  color: $gray-500;
}

// Record List
.record-list {
  flex: 1;
  padding: $spacing-page;
}

.date-group {
  margin-bottom: $spacing-lg;
}

.date-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: $spacing-sm;
  padding: 0 $spacing-xs;
}

.date-text {
  font-size: $font-body;
  font-weight: $font-weight-medium;
  color: $gray-700;
}

.date-summary {
  font-size: $font-caption;
  color: $gray-500;
}

.group-records {
  background: $white;
  border-radius: $radius-card;
  overflow: hidden;
  box-shadow: $shadow-card;
  
  :deep(.record-card) {
    margin: 0;
    border-radius: 0;
    box-shadow: none;
    
    &:not(:last-child) {
      border-bottom: 2rpx solid $gray-100;
    }
  }
}

// States
.loading-state {
  padding: $spacing-xl 0;
}

.load-more, .no-more {
  text-align: center;
  padding: $spacing-lg;
  font-size: $font-caption;
  color: $gray-500;
}

.load-more {
  color: $brand-red;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: $spacing-xxl 0;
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

// FAB
.fab {
  position: fixed;
  right: $spacing-page;
  bottom: calc(#{$height-tabbar} + #{$spacing-xl} + env(safe-area-inset-bottom));
  width: 112rpx;
  height: 112rpx;
  background: $brand-red;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 8rpx 24rpx rgba(216, 50, 44, 0.4);
  
  &:active {
    transform: scale(0.95);
  }
}

.fab-icon {
  font-size: 56rpx;
  color: $white;
  font-weight: 300;
}

// Filter Popup
.filter-popup {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 1000;
}

.popup-mask {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
}

.popup-content {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: $white;
  border-radius: $radius-card $radius-card 0 0;
  max-height: 80vh;
  display: flex;
  flex-direction: column;
  animation: slideUp 0.3s ease;
}

@keyframes slideUp {
  from {
    transform: translateY(100%);
  }
  to {
    transform: translateY(0);
  }
}

.popup-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: $spacing-lg;
  border-bottom: 2rpx solid $gray-100;
}

.popup-title {
  font-size: $font-h3;
  font-weight: $font-weight-medium;
  color: $gray-900;
}

.popup-close {
  font-size: 48rpx;
  color: $gray-500;
  line-height: 1;
}

.popup-body {
  flex: 1;
  overflow-y: auto;
  padding: $spacing-lg;
}

.filter-group {
  margin-bottom: $spacing-xl;
}

.filter-label {
  display: block;
  font-size: $font-body;
  font-weight: $font-weight-medium;
  color: $gray-700;
  margin-bottom: $spacing-md;
}

.filter-options {
  display: flex;
  gap: $spacing-sm;
  
  &.wrap {
    flex-wrap: wrap;
  }
}

.filter-option {
  padding: $spacing-sm $spacing-lg;
  background: $gray-050;
  border-radius: $radius-button;
  font-size: $font-body;
  color: $gray-700;
  
  &.active {
    background: $brand-red;
    color: $white;
  }
}

.date-inputs {
  display: flex;
  align-items: center;
  gap: $spacing-sm;
}

.date-input {
  flex: 1;
  height: 80rpx;
  background: $gray-050;
  border-radius: $radius-input;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: $font-body;
  color: $gray-700;
}

.date-separator {
  color: $gray-500;
}

.popup-footer {
  display: flex;
  gap: $spacing-md;
  padding: $spacing-lg;
  border-top: 2rpx solid $gray-100;
  padding-bottom: calc(#{$spacing-lg} + env(safe-area-inset-bottom));
  
  :deep(.g-button) {
    flex: 1;
  }
}
</style>
