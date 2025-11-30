<template>
  <view class="g-tag" :class="[`g-tag--${type}`, `g-tag--${size}`]">
    <slot>{{ text }}</slot>
  </view>
</template>

<script setup>
defineProps({
  text: {
    type: String,
    default: ''
  },
  type: {
    type: String,
    default: 'default', // default, pending, completed, important, income, expense
    validator: (v) => ['default', 'pending', 'completed', 'important', 'income', 'expense'].includes(v)
  },
  size: {
    type: String,
    default: 'default', // small, default
    validator: (v) => ['small', 'default'].includes(v)
  }
})
</script>

<style lang="scss" scoped>
@import '@/styles/variables.scss';

.g-tag {
  display: inline-flex;
  align-items: center;
  border-radius: $radius-tag;
  font-size: $font-caption;
  white-space: nowrap;
  
  // Sizes
  &--small {
    padding: 4rpx 12rpx;
    font-size: 20rpx;
  }
  
  &--default {
    padding: 8rpx 16rpx;
  }
  
  // Types
  &--default {
    background: $gray-050;
    color: $gray-700;
  }
  
  &--pending {
    background: #FFF7E6;
    color: $warning-orange;
  }
  
  &--completed {
    background: #E6F8F0;
    color: $income-green;
  }
  
  &--important {
    background: rgba($brand-gold, 0.1);
    color: $brand-gold;
  }
  
  &--income {
    background: rgba($income-green, 0.1);
    color: $income-green;
  }
  
  &--expense {
    background: rgba($expense-red, 0.1);
    color: $expense-red;
  }
}
</style>
