<template>
  <view class="page">
    <!-- Header -->
    <view class="header-card">
      <text class="header-title">家庭共享</text>
      <text class="header-desc">与家人共享礼金数据，共同管理人情往来</text>
    </view>
    
    <!-- Data Switcher (if has shared data) -->
    <view v-if="shareRelations.length > 0" class="switcher-card">
      <text class="switcher-label">当前查看</text>
      <picker mode="selector" :range="dataSourceOptions" :value="currentDataSourceIndex" @change="switchDataSource">
        <view class="switcher-value">
          <text class="switcher-text">{{ dataSourceOptions[currentDataSourceIndex] }}</text>
          <text class="switcher-arrow">▼</text>
        </view>
      </picker>
      <view v-if="isViewingSharedData" class="readonly-badge">
        <text class="readonly-text">只读</text>
      </view>
    </view>
    
    <!-- My Invitations -->
    <view class="section">
      <view class="section-header">
        <text class="section-title">我的邀请</text>
        <text class="section-subtitle">生成邀请码，邀请家人查看我的数据</text>
      </view>
      
      <view v-if="myInviteCode" class="invite-card">
        <view class="invite-code-wrapper">
          <text class="invite-label">邀请码</text>
          <text class="invite-code">{{ myInviteCode }}</text>
          <view class="copy-button" @click="copyInviteCode">
            <text class="copy-text">复制</text>
          </view>
        </view>
        <view class="invite-info">
          <text class="invite-expires">有效期：{{ inviteExpiresText }}</text>
        </view>
      </view>
      
      <GButton 
        v-if="!myInviteCode"
        type="primary" 
        block
        @click="generateInviteCode"
      >
        生成邀请码
      </GButton>
      
      <GButton 
        v-else
        type="secondary" 
        block
        @click="regenerateInviteCode"
      >
        重新生成
      </GButton>
    </view>
    
    <!-- Join by Code -->
    <view class="section">
      <view class="section-header">
        <text class="section-title">加入家庭</text>
        <text class="section-subtitle">输入邀请码，查看家人的礼金数据</text>
      </view>
      
      <view class="join-card">
        <input 
          class="join-input"
          v-model="joinCode"
          placeholder="请输入6位邀请码"
          maxlength="6"
        />
        <GButton 
          type="primary"
          :disabled="joinCode.length !== 6"
          @click="joinByCode"
        >
          加入
        </GButton>
      </view>
    </view>
    
    <!-- Share Relations -->
    <view v-if="shareRelations.length > 0" class="section">
      <view class="section-header">
        <text class="section-title">共享关系</text>
        <text class="section-subtitle">{{ shareRelations.length }} 个共享关系</text>
      </view>
      
      <view class="relations-list">
        <view 
          v-for="relation in shareRelations" 
          :key="relation.id"
          class="relation-item"
        >
          <view class="relation-left">
            <view class="relation-avatar">
              <text class="avatar-text">{{ getAvatarText(relation) }}</text>
            </view>
            <view class="relation-info">
              <text class="relation-name">{{ getRelationName(relation) }}</text>
              <text class="relation-role">{{ getRelationRole(relation) }}</text>
            </view>
          </view>
          <view class="relation-right">
            <text class="relation-date">{{ formatDate(relation.created_at) }}</text>
            <view 
              v-if="relation.is_owner"
              class="revoke-button"
              @click="revokeShare(relation)"
            >
              <text class="revoke-text">撤销</text>
            </view>
          </view>
        </view>
      </view>
    </view>
    
    <!-- Empty State -->
    <view v-else class="empty-state">
      <text class="empty-icon">👨‍👩‍👧‍👦</text>
      <text class="empty-title">还没有共享关系</text>
      <text class="empty-text">生成邀请码或输入邀请码开始共享</text>
    </view>
  </view>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useShareStore } from '@/store/share'
import GButton from '@/components/GButton.vue'

const shareStore = useShareStore()

// State
const myInviteCode = ref('')
const inviteExpiresAt = ref(null)
const joinCode = ref('')
const currentDataSourceIndex = ref(0)

// Computed
const shareRelations = computed(() => shareStore.relations || [])

const dataSourceOptions = computed(() => {
  const options = ['我的数据']
  shareRelations.value.forEach(relation => {
    if (!relation.is_owner) {
      // I'm viewing someone else's data
      options.push(relation.sharer_nickname + '的数据')
    }
  })
  return options
})

const isViewingSharedData = computed(() => currentDataSourceIndex.value > 0)

const inviteExpiresText = computed(() => {
  if (!inviteExpiresAt.value) return ''
  
  const now = new Date()
  const expires = new Date(inviteExpiresAt.value)
  const diffMs = expires - now
  const diffHours = Math.floor(diffMs / (1000 * 60 * 60))
  const diffMinutes = Math.floor((diffMs % (1000 * 60 * 60)) / (1000 * 60))
  
  if (diffHours > 0) {
    return `${diffHours}小时${diffMinutes}分钟`
  }
  return `${diffMinutes}分钟`
})

// Methods
const generateInviteCode = async () => {
  try {
    const result = await shareStore.generateInviteCode()
    myInviteCode.value = result.invite_code
    inviteExpiresAt.value = result.expires_at
    
    uni.showToast({
      title: '邀请码已生成',
      icon: 'success'
    })
  } catch (error) {
    console.error('Generate invite failed:', error)
    uni.showToast({
      title: '生成失败',
      icon: 'none'
    })
  }
}

const regenerateInviteCode = () => {
  uni.showModal({
    title: '重新生成',
    content: '重新生成后，旧的邀请码将失效，确定继续吗？',
    success: (res) => {
      if (res.confirm) {
        generateInviteCode()
      }
    }
  })
}

const copyInviteCode = () => {
  uni.setClipboardData({
    data: myInviteCode.value,
    success: () => {
      uni.showToast({
        title: '已复制到剪贴板',
        icon: 'success'
      })
    }
  })
}

const joinByCode = async () => {
  if (joinCode.value.length !== 6) return
  
  try {
    await shareStore.acceptInvite(joinCode.value)
    
    uni.showToast({
      title: '加入成功',
      icon: 'success'
    })
    
    joinCode.value = ''
    await shareStore.fetchShareRelations()
  } catch (error) {
    console.error('Join failed:', error)
    uni.showToast({
      title: error.message || '加入失败',
      icon: 'none'
    })
  }
}

const switchDataSource = (e) => {
  currentDataSourceIndex.value = e.detail.value
  
  if (currentDataSourceIndex.value === 0) {
    // Switch to my data
    shareStore.switchToMyData()
    uni.showToast({
      title: '已切换到我的数据',
      icon: 'success'
    })
  } else {
    // Switch to shared data
    const relation = shareRelations.value.filter(r => !r.is_owner)[currentDataSourceIndex.value - 1]
    if (relation) {
      shareStore.switchToSharer(currentDataSourceIndex.value - 1)
      uni.showToast({
        title: `已切换到${relation.sharer_nickname}的数据`,
        icon: 'success'
      })
    }
  }
}

const revokeShare = (relation) => {
  uni.showModal({
    title: '撤销共享',
    content: `确定要撤销与 ${relation.viewer_nickname} 的共享吗？撤销后对方将无法查看您的数据。`,
    confirmText: '撤销',
    confirmColor: '#E53935',
    success: async (res) => {
      if (res.confirm) {
        try {
          await shareStore.revokeShare(relation.id)
          
          uni.showToast({
            title: '已撤销共享',
            icon: 'success'
          })
          
          await shareStore.fetchShareRelations()
        } catch (error) {
          console.error('Revoke failed:', error)
          uni.showToast({
            title: '撤销失败',
            icon: 'none'
          })
        }
      }
    }
  })
}

const getAvatarText = (relation) => {
  const name = relation.is_owner ? relation.viewer_nickname : relation.sharer_nickname
  return name ? name.charAt(0) : '?'
}

const getRelationName = (relation) => {
  return relation.is_owner ? relation.viewer_nickname : relation.sharer_nickname
}

const getRelationRole = (relation) => {
  return relation.is_owner ? '查看我的数据' : '我查看TA的数据'
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  const now = new Date()
  const diffDays = Math.floor((now - date) / (1000 * 60 * 60 * 24))
  
  if (diffDays === 0) return '今天'
  if (diffDays === 1) return '昨天'
  if (diffDays < 7) return `${diffDays}天前`
  
  return `${date.getMonth() + 1}/${date.getDate()}`
}

// Lifecycle
onMounted(async () => {
  try {
    await shareStore.fetchShareRelations()
  } catch (error) {
    console.error('Fetch relations failed:', error)
  }
})
</script>

<style lang="scss" scoped>
@import '@/styles/variables.scss';

.page {
  min-height: 100vh;
  background: $gray-050;
  padding: $spacing-page;
  padding-bottom: calc(#{$spacing-page} + env(safe-area-inset-bottom));
}

// Header
.header-card {
  @include card-style;
  text-align: center;
  margin-bottom: $spacing-lg;
}

.header-title {
  display: block;
  font-size: $font-h2;
  font-weight: $font-weight-semibold;
  color: $gray-900;
  margin-bottom: $spacing-xs;
}

.header-desc {
  display: block;
  font-size: $font-caption;
  color: $gray-600;
}

// Data Switcher
.switcher-card {
  @include card-style;
  display: flex;
  align-items: center;
  gap: $spacing-md;
  margin-bottom: $spacing-lg;
}

.switcher-label {
  font-size: $font-caption;
  color: $gray-600;
}

.switcher-value {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: $spacing-sm $spacing-md;
  background: $gray-050;
  border-radius: $radius-md;
}

.switcher-text {
  font-size: $font-body;
  color: $gray-900;
  font-weight: $font-weight-medium;
}

.switcher-arrow {
  font-size: $font-caption;
  color: $gray-400;
}

.readonly-badge {
  padding: 4rpx $spacing-sm;
  background: rgba($warning-orange, 0.1);
  border-radius: $radius-sm;
}

.readonly-text {
  font-size: $font-caption;
  color: $warning-orange;
}

// Section
.section {
  margin-bottom: $spacing-xl;
}

.section-header {
  margin-bottom: $spacing-md;
}

.section-title {
  display: block;
  font-size: $font-h3;
  font-weight: $font-weight-medium;
  color: $gray-900;
  margin-bottom: $spacing-xs;
}

.section-subtitle {
  display: block;
  font-size: $font-caption;
  color: $gray-500;
}

// Invite Card
.invite-card {
  @include card-style;
  margin-bottom: $spacing-md;
}

.invite-code-wrapper {
  display: flex;
  align-items: center;
  gap: $spacing-md;
  margin-bottom: $spacing-md;
}

.invite-label {
  font-size: $font-caption;
  color: $gray-600;
}

.invite-code {
  flex: 1;
  font-size: $font-h1;
  font-weight: $font-weight-bold;
  color: $brand-red;
  letter-spacing: 8rpx;
  text-align: center;
}

.copy-button {
  padding: $spacing-sm $spacing-lg;
  background: $brand-red;
  border-radius: $radius-md;
  
  &:active {
    opacity: 0.85;
  }
}

.copy-text {
  font-size: $font-caption;
  color: $white;
}

.invite-info {
  padding-top: $spacing-md;
  border-top: 2rpx solid $gray-100;
}

.invite-expires {
  font-size: $font-caption;
  color: $warning-orange;
}

// Join Card
.join-card {
  @include card-style;
  display: flex;
  gap: $spacing-md;
}

.join-input {
  flex: 1;
  height: $height-input;
  border: 2rpx solid $gray-200;
  border-radius: $radius-input;
  padding: 0 $spacing-lg;
  font-size: $font-h3;
  font-weight: $font-weight-medium;
  text-align: center;
  letter-spacing: 8rpx;
  
  &:focus {
    border-color: $brand-red;
  }
}

// Relations List
.relations-list {
  display: flex;
  flex-direction: column;
  gap: $spacing-sm;
}

.relation-item {
  @include card-style;
  @include flex-between;
}

.relation-left {
  display: flex;
  align-items: center;
  gap: $spacing-md;
  flex: 1;
}

.relation-avatar {
  width: 80rpx;
  height: 80rpx;
  border-radius: 50%;
  background: $brand-gradient;
  @include flex-center;
}

.avatar-text {
  font-size: $font-h3;
  font-weight: $font-weight-semibold;
  color: $white;
}

.relation-info {
  display: flex;
  flex-direction: column;
  gap: $spacing-xs;
}

.relation-name {
  font-size: $font-body;
  font-weight: $font-weight-medium;
  color: $gray-900;
}

.relation-role {
  font-size: $font-caption;
  color: $gray-500;
}

.relation-right {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: $spacing-sm;
}

.relation-date {
  font-size: $font-caption;
  color: $gray-400;
}

.revoke-button {
  padding: 4rpx $spacing-md;
  background: rgba($error-red, 0.1);
  border-radius: $radius-sm;
  
  &:active {
    background: rgba($error-red, 0.2);
  }
}

.revoke-text {
  font-size: $font-caption;
  color: $error-red;
}

// Empty State
.empty-state {
  @include card-style;
  @include flex-center;
  flex-direction: column;
  padding: $spacing-xxl;
  gap: $spacing-md;
  margin-top: $spacing-xl;
}

.empty-icon {
  font-size: 120rpx;
  opacity: 0.5;
}

.empty-title {
  font-size: $font-h3;
  font-weight: $font-weight-medium;
  color: $gray-700;
}

.empty-text {
  font-size: $font-body;
  color: $gray-500;
  text-align: center;
}
</style>
