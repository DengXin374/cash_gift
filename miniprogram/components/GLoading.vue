<template>
  <view class="g-loading" :class="{ 'g-loading--fullscreen': fullscreen }">
    <view class="g-loading__spinner"></view>
    <text v-if="text" class="g-loading__text">{{ text }}</text>
  </view>
</template>

<script setup>
defineProps({
  text: {
    type: String,
    default: '正在为你算清这笔人情账…'
  },
  fullscreen: {
    type: Boolean,
    default: false
  }
})
</script>

<style lang="scss" scoped>
@import '@/styles/variables.scss';

.g-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: $spacing-xl;
  
  &--fullscreen {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba($white, 0.9);
    z-index: 1000;
  }
  
  &__spinner {
    width: 64rpx;
    height: 64rpx;
    border: 6rpx solid $gray-200;
    border-top-color: $brand-red;
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
  }
  
  &__text {
    margin-top: $spacing-md;
    font-size: $font-caption;
    color: $gray-600;
    text-align: center;
  }
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
</style>
