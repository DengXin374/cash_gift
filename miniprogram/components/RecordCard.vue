<template>
  <view class="record-card-wrapper">
    <view 
      class="record-card" 
      :class="{ swiped: isSwiped }"
      @touchstart="onTouchStart"
      @touchmove="onTouchMove"
      @touchend="onTouchEnd"
      @click="handleClick"
      :style="{ transform: `translateX(${translateX}px)` }"
    >
      <view class="record-left">
        <view class="avatar">{{ record.contact_name?.charAt(0) || '?' }}</view>
        <view class="record-info">
          <text class="record-name">{{ record.contact_name }}</text>
          <view class="record-meta">
            <text class="tag">{{ record.event_type }}</text>
            <text class="record-date">{{ formatDate(record.event_date) }}</text>
          </view>
        </view>
      </view>
      <view class="record-right">
        <text class="record-amount" :class="record.direction === 1 ? 'income' : 'expense'">
          {{ record.direction === 1 ? '+' : '-' }}{{ formatAmount(record.amount) }}
        </text>
        <text class="record-direction">{{ record.direction === 1 ? '收入' : '支出' }}</text>
      </view>
    </view>
    <!-- 删除按钮 -->
    <view class="delete-btn" @click.stop="handleDelete">
      <text class="delete-text">删除</text>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  record: {
    type: Object,
    required: true
  }
})

const emit = defineEmits(['click', 'delete'])

// 滑动相关状态
const translateX = ref(0)
const isSwiped = ref(false)
const startX = ref(0)
const startY = ref(0)
const isMoving = ref(false)
const deleteWidth = 160 // 删除按钮宽度 rpx -> px 约 80px

// 获取显示单位设置
const getDisplayUnit = () => {
  return uni.getStorageSync('display_unit') || '元'
}

// 格式化金额
const formatAmount = (amount) => {
  const unit = getDisplayUnit()
  const num = parseFloat(amount) || 0
  
  if (unit === '万元') {
    return '¥' + (num / 10000).toFixed(2) + '万'
  } else if (unit === '千元') {
    return '¥' + (num / 1000).toFixed(2) + '千'
  }
  return '¥' + num.toLocaleString()
}

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  const month = date.getMonth() + 1
  const day = date.getDate()
  return `${month}月${day}日`
}

// 触摸事件处理
const onTouchStart = (e) => {
  startX.value = e.touches[0].clientX
  startY.value = e.touches[0].clientY
  isMoving.value = false
}

const onTouchMove = (e) => {
  const currentX = e.touches[0].clientX
  const currentY = e.touches[0].clientY
  const diffX = currentX - startX.value
  const diffY = currentY - startY.value
  
  // 判断是否为水平滑动
  if (Math.abs(diffX) > Math.abs(diffY) && Math.abs(diffX) > 10) {
    isMoving.value = true
    
    if (isSwiped.value) {
      // 已经展开状态，向右滑动收起
      translateX.value = Math.min(0, Math.max(-80, diffX - 80))
    } else {
      // 收起状态，向左滑动展开
      translateX.value = Math.min(0, Math.max(-80, diffX))
    }
  }
}

const onTouchEnd = () => {
  if (!isMoving.value) return
  
  // 判断最终状态
  if (translateX.value < -40) {
    // 展开删除按钮
    translateX.value = -80
    isSwiped.value = true
  } else {
    // 收起
    translateX.value = 0
    isSwiped.value = false
  }
}

const handleClick = () => {
  if (isMoving.value) return
  
  if (isSwiped.value) {
    // 收起删除按钮
    translateX.value = 0
    isSwiped.value = false
  } else {
    emit('click')
  }
}

const handleDelete = () => {
  uni.showModal({
    title: '确认删除',
    content: '删除后无法恢复，确定要删除这条记录吗？',
    confirmText: '删除',
    confirmColor: '#E53935',
    success: (res) => {
      if (res.confirm) {
        emit('delete', props.record.id)
      }
      // 收起删除按钮
      translateX.value = 0
      isSwiped.value = false
    }
  })
}
</script>

<style lang="scss" scoped>
@import '@/styles/variables.scss';

.record-card-wrapper {
  position: relative;
  overflow: hidden;
}

.record-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #ffffff;
  padding: $spacing-card-v $spacing-card-h;
  transition: transform 0.2s ease;
  position: relative;
  z-index: 1;
}

.record-left {
  display: flex;
  align-items: center;
  flex: 1;
  min-width: 0; // 防止 flex 子元素溢出
}

.avatar {
  width: 80rpx;
  height: 80rpx;
  min-width: 80rpx;
  border-radius: 50%;
  background: $gray-100;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: $font-h3;
  color: $gray-700;
  margin-right: 24rpx;
}

.record-info {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-width: 0;
}

.record-name {
  font-size: $font-h3;
  color: $gray-900;
  margin-bottom: 8rpx;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.record-meta {
  display: flex;
  align-items: center;
  gap: 16rpx;
}

.tag {
  background: $gray-050;
  color: $gray-700;
  padding: 4rpx 16rpx;
  border-radius: $radius-tag;
  font-size: $font-caption;
  flex-shrink: 0;
}

.record-date {
  font-size: $font-caption;
  color: $gray-500;
}

.record-right {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  margin-left: $spacing-md;
  flex-shrink: 0;
}

.record-amount {
  font-size: $font-amount;
  font-weight: 600;
  white-space: nowrap;
  
  &.income {
    color: $income-green;
  }
  
  &.expense {
    color: $expense-red;
  }
}

.record-direction {
  font-size: $font-caption;
  color: $gray-500;
}

// 删除按钮
.delete-btn {
  position: absolute;
  right: 0;
  top: 0;
  bottom: 0;
  width: 160rpx;
  background: $error-red;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 0;
}

.delete-text {
  color: #ffffff;
  font-size: $font-body;
  font-weight: $font-weight-medium;
}
</style>
