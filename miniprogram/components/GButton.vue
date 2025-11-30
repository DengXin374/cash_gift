<template>
  <button
    class="g-button"
    :class="[
      `g-button--${type}`,
      `g-button--${size}`,
      { 'g-button--block': block, 'g-button--disabled': disabled, 'g-button--loading': loading }
    ]"
    :disabled="disabled || loading"
    :open-type="openType"
    @click="handleClick"
    @getuserinfo="$emit('getuserinfo', $event)"
    @getphonenumber="$emit('getphonenumber', $event)"
  >
    <view v-if="loading" class="g-button__loading">
      <view class="loading-spinner"></view>
    </view>
    <view v-if="icon && !loading" class="g-button__icon">
      <image :src="icon" mode="aspectFit" />
    </view>
    <text class="g-button__text"><slot /></text>
  </button>
</template>

<script setup>
const props = defineProps({
  type: {
    type: String,
    default: 'primary', // primary, secondary, text, danger
    validator: (v) => ['primary', 'secondary', 'text', 'danger'].includes(v)
  },
  size: {
    type: String,
    default: 'default', // small, default, large
    validator: (v) => ['small', 'default', 'large'].includes(v)
  },
  block: {
    type: Boolean,
    default: false
  },
  disabled: {
    type: Boolean,
    default: false
  },
  loading: {
    type: Boolean,
    default: false
  },
  icon: {
    type: String,
    default: ''
  },
  openType: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['click', 'getuserinfo', 'getphonenumber'])

const handleClick = (e) => {
  if (!props.disabled && !props.loading) {
    emit('click', e)
  }
}
</script>

<style lang="scss" scoped>
@import '@/styles/variables.scss';

.g-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: none;
  border-radius: $radius-button;
  font-family: inherit;
  font-weight: $font-weight-medium;
  transition: opacity $transition-fast, background $transition-fast;
  
  &::after {
    border: none;
  }
  
  // Types
  &--primary {
    background: $brand-red;
    color: $white;
    
    &:active:not(.g-button--disabled) {
      opacity: 0.85;
    }
  }
  
  &--secondary {
    background: $white;
    color: $brand-red;
    border: 2rpx solid $brand-red;
    
    &:active:not(.g-button--disabled) {
      background: rgba($brand-red, 0.05);
    }
  }
  
  &--text {
    background: transparent;
    color: $gray-600;
    
    &:active:not(.g-button--disabled) {
      color: $gray-800;
    }
  }
  
  &--danger {
    background: $error-red;
    color: $white;
    
    &:active:not(.g-button--disabled) {
      opacity: 0.85;
    }
  }
  
  // Sizes
  &--small {
    height: $height-button-sm;
    padding: 0 $spacing-lg;
    font-size: $font-caption;
  }
  
  &--default {
    height: $height-button;
    padding: 0 $spacing-xl;
    font-size: $font-body;
  }
  
  &--large {
    height: $height-button-lg;
    padding: 0 $spacing-xxl;
    font-size: $font-h3;
  }
  
  // Block
  &--block {
    display: flex;
    width: 100%;
  }
  
  // Disabled
  &--disabled {
    background: $gray-300 !important;
    color: $gray-500 !important;
    border-color: $gray-300 !important;
    pointer-events: none;
  }
  
  // Loading
  &--loading {
    pointer-events: none;
  }
  
  &__loading {
    margin-right: $spacing-sm;
  }
  
  &__icon {
    margin-right: $spacing-sm;
    
    image {
      width: 32rpx;
      height: 32rpx;
    }
  }
  
  &__text {
    line-height: 1;
  }
}

.loading-spinner {
  width: 32rpx;
  height: 32rpx;
  border: 4rpx solid currentColor;
  border-top-color: transparent;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
</style>
