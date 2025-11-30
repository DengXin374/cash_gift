<template>
  <view class="empty-state">
    <image 
      v-if="image" 
      :src="image" 
      mode="aspectFit" 
      class="empty-state__image"
    />
    <view v-else class="empty-state__icon">
      <text>📝</text>
    </view>
    <text class="empty-state__text">{{ text }}</text>
    <text v-if="subText" class="empty-state__subtext">{{ subText }}</text>
    <view v-if="showAction" class="empty-state__action">
      <slot name="action">
        <GButton type="primary" @click="$emit('action')">
          {{ actionText }}
        </GButton>
      </slot>
    </view>
  </view>
</template>

<script setup>
import GButton from './GButton.vue'

defineProps({
  image: {
    type: String,
    default: ''
  },
  text: {
    type: String,
    default: '这里还空空的，记一笔试试吧'
  },
  subText: {
    type: String,
    default: ''
  },
  showAction: {
    type: Boolean,
    default: false
  },
  actionText: {
    type: String,
    default: '去添加'
  }
})

defineEmits(['action'])
</script>

<style lang="scss" scoped>
@import '@/styles/variables.scss';

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: $spacing-xxl $spacing-page;
  
  &__image {
    width: 240rpx;
    height: 240rpx;
    margin-bottom: $spacing-lg;
  }
  
  &__icon {
    width: 160rpx;
    height: 160rpx;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 80rpx;
    margin-bottom: $spacing-lg;
  }
  
  &__text {
    font-size: $font-body;
    color: $gray-600;
    text-align: center;
    line-height: $line-height-body;
  }
  
  &__subtext {
    font-size: $font-caption;
    color: $gray-500;
    text-align: center;
    margin-top: $spacing-xs;
  }
  
  &__action {
    margin-top: $spacing-xl;
  }
}
</style>
