<template>
  <view class="page">
    <!-- Search Bar -->
    <view class="search-bar">
      <view class="search-input-wrapper">
        <text class="search-icon">🔍</text>
        <input 
          class="search-input"
          v-model="searchText"
          placeholder="搜索联系人"
          @input="handleSearch"
        />
      </view>
    </view>
    
    <!-- Contacts List -->
    <scroll-view class="contacts-list" scroll-y>
      <view 
        v-for="contact in filteredContacts" 
        :key="contact.id"
        class="contact-item"
        @click="goToDetail(contact.id)"
      >
        <view class="contact-avatar">
          <text class="avatar-text">{{ contact.name.charAt(0) }}</text>
        </view>
        <view class="contact-info">
          <view class="contact-header">
            <text class="contact-name">{{ contact.name }}</text>
            <view v-if="contact.relation_type" class="relation-tag">
              <text class="tag-text">{{ contact.relation_type }}</text>
            </view>
          </view>
          <view class="contact-stats">
            <text class="stat-text">{{ contact.record_count || 0 }}笔往来</text>
            <text class="stat-divider">·</text>
            <text 
              class="stat-balance"
              :class="getBalanceClass(contact.net_balance)"
            >
              {{ formatBalance(contact.net_balance) }}
            </text>
          </view>
        </view>
        <text class="contact-arrow">›</text>
      </view>
      
      <!-- Empty State -->
      <view v-if="filteredContacts.length === 0" class="empty-state">
        <text class="empty-icon">👥</text>
        <text class="empty-text">{{ searchText ? '未找到联系人' : '还没有联系人' }}</text>
      </view>
    </scroll-view>
  </view>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { onShow, onPullDownRefresh } from '@dcloudio/uni-app'
import { useContactsStore } from '@/store/contacts'

const contactsStore = useContactsStore()

const searchText = ref('')

// Computed
const contacts = computed(() => contactsStore.contacts || [])

const filteredContacts = computed(() => {
  if (!searchText.value) return contacts.value
  
  const query = searchText.value.toLowerCase()
  return contacts.value.filter(c => 
    c.name.toLowerCase().includes(query) ||
    c.relation_type?.toLowerCase().includes(query)
  )
})

// Methods
const handleSearch = () => {
  // Search is handled by computed property
}

const formatBalance = (balance) => {
  if (!balance) return '¥0'
  const absBalance = Math.abs(balance)
  const prefix = balance >= 0 ? '+' : '-'
  return `${prefix}¥${absBalance.toLocaleString()}`
}

const getBalanceClass = (balance) => {
  if (!balance) return ''
  return balance >= 0 ? 'positive' : 'negative'
}

const goToDetail = (id) => {
  uni.navigateTo({
    url: `/pages/contacts/detail?id=${id}`
  })
}

const fetchContacts = async () => {
  try {
    await contactsStore.fetchContacts()
  } catch (error) {
    console.error('Fetch contacts failed:', error)
  }
}

// Lifecycle
onMounted(() => {
  fetchContacts()
})

// 页面显示时刷新
onShow(() => {
  fetchContacts()
})

onPullDownRefresh(async () => {
  await fetchContacts()
  uni.stopPullDownRefresh()
})
</script>

<style lang="scss" scoped>
@import '@/styles/variables.scss';

.page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: $gray-050;
}

// Search Bar
.search-bar {
  background: $white;
  padding: $spacing-md $spacing-page;
  border-bottom: 2rpx solid $gray-100;
}

.search-input-wrapper {
  display: flex;
  align-items: center;
  gap: $spacing-sm;
  background: $gray-050;
  border-radius: $radius-button;
  padding: 0 $spacing-lg;
  height: 72rpx;
}

.search-icon {
  font-size: $font-h3;
}

.search-input {
  flex: 1;
  font-size: $font-body;
  color: $gray-900;
}

// Contacts List
.contacts-list {
  flex: 1;
  padding: $spacing-page;
}

.contact-item {
  @include card-style;
  display: flex;
  align-items: center;
  gap: $spacing-md;
  margin-bottom: $spacing-sm;
  
  &:active {
    background: $gray-050;
  }
}

.contact-avatar {
  width: 80rpx;
  height: 80rpx;
  border-radius: 50%;
  background: $brand-gradient;
  @include flex-center;
  flex-shrink: 0;
}

.avatar-text {
  font-size: $font-h3;
  font-weight: $font-weight-semibold;
  color: $white;
}

.contact-info {
  flex: 1;
  min-width: 0;
}

.contact-header {
  display: flex;
  align-items: center;
  gap: $spacing-sm;
  margin-bottom: $spacing-xs;
}

.contact-name {
  font-size: $font-body;
  font-weight: $font-weight-medium;
  color: $gray-900;
}

.relation-tag {
  padding: 2rpx $spacing-sm;
  background: $gray-100;
  border-radius: $radius-sm;
}

.tag-text {
  font-size: 20rpx;
  color: $gray-600;
}

.contact-stats {
  display: flex;
  align-items: center;
  gap: $spacing-xs;
}

.stat-text {
  font-size: $font-caption;
  color: $gray-500;
}

.stat-divider {
  font-size: $font-caption;
  color: $gray-300;
}

.stat-balance {
  font-size: $font-caption;
  font-weight: $font-weight-medium;
  
  &.positive {
    color: $income-green;
  }
  
  &.negative {
    color: $expense-red;
  }
}

.contact-arrow {
  font-size: $font-h2;
  color: $gray-300;
  flex-shrink: 0;
}

// Empty State
.empty-state {
  @include flex-center;
  flex-direction: column;
  padding: $spacing-xxl;
  gap: $spacing-md;
}

.empty-icon {
  font-size: 120rpx;
  opacity: 0.5;
}

.empty-text {
  font-size: $font-body;
  color: $gray-500;
}
</style>
