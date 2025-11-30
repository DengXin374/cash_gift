<template>
  <view v-if="visible" class="confirm-dialog">
    <view class="confirm-dialog__mask" @click="handleMaskClick"></view>
    <view class="confirm-dialog__content">
      <view v-if="title" class="confirm-dialog__title">{{ title }}</view>
      <view class="confirm-dialog__message">
        <slot>{{ message }}</slot>
      </view>
      <view class="confirm-dialog__actions">
        <view 
          class="confirm-dialog__btn confirm-dialog__btn--cancel" 
          @click="handleCancel"
        >
          {{ cancelText }}
        </view>
        <view 
          class="confirm-dialog__btn confirm-dialog__btn--confirm"
          :class="{ 'confirm-dialog__btn--danger': danger }"
          @click="handleConfirm"
        >
          {{ confirmText }}
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false
  },
  title: {
    type: String,
    default: ''
  },
  message: {
    type: String,
    default: '确定要执行此操作吗？'
  },
  cancelText: {
    type: String,
    default: '取消'
  },
  confirmText: {
    type: String,
    default: '确认'
  },
  danger: {
    type: Boolean,
    default: false
  },
  closeOnMask: {
    type: Boolean,
    default: true
  }
})

const emit = defineEmits(['update:modelValue', 'confirm', 'cancel'])

const visible = ref(props.modelValue)

watch(() => props.modelValue, (val) => {
  visible.value = val
})

const close = () => {
  visible.value = false
  emit('update:modelValue', false)
}

const handleMaskClick = () => {
  if (props.closeOnMask) {
    close()
    emit('cancel')
  }
}

const handleCancel = () => {
  close()
  emit('cancel')
}

const handleConfirm = () => {
  close()
  emit('confirm')
}

defineExpose({ close })
</script>

<style lang="scss" scoped>
@import '@/styles/variables.scss';

.confirm-dialog {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 1500;
  display: flex;
  align-items: center;
  justify-content: center;
  
  &__mask {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
  }
  
  &__content {
    position: relative;
    width: 560rpx;
    background: $white;
    border-radius: $radius-card;
    overflow: hidden;
    animation: dialogIn 0.25s ease;
  }
  
  &__title {
    padding: $spacing-xl $spacing-xl $spacing-md;
    font-size: $font-h3;
    font-weight: $font-weight-medium;
    color: $gray-900;
    text-align: center;
  }
  
  &__message {
    padding: $spacing-lg $spacing-xl $spacing-xl;
    font-size: $font-body;
    color: $gray-700;
    text-align: center;
    line-height: $line-height-body;
  }
  
  &__actions {
    display: flex;
    border-top: 2rpx solid $gray-100;
  }
  
  &__btn {
    flex: 1;
    height: 100rpx;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: $font-body;
    font-weight: $font-weight-medium;
    
    &:active {
      background: $gray-050;
    }
    
    &--cancel {
      color: $gray-600;
      border-right: 2rpx solid $gray-100;
    }
    
    &--confirm {
      color: $brand-red;
    }
    
    &--danger {
      color: $error-red;
    }
  }
}

@keyframes dialogIn {
  from {
    opacity: 0;
    transform: scale(0.9);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}
</style>
