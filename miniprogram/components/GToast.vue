<template>
  <view v-if="visible" class="g-toast" :class="[`g-toast--${type}`]">
    <view class="g-toast__icon" v-if="showIcon">
      <text v-if="type === 'success'">✓</text>
      <text v-else-if="type === 'warning'">!</text>
      <text v-else-if="type === 'error'">×</text>
      <text v-else>ℹ</text>
    </view>
    <text class="g-toast__text">{{ message }}</text>
  </view>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'

const props = defineProps({
  message: {
    type: String,
    default: ''
  },
  type: {
    type: String,
    default: 'success', // success, warning, error, info
    validator: (v) => ['success', 'warning', 'error', 'info'].includes(v)
  },
  duration: {
    type: Number,
    default: 2000 // 1.5-2秒自动消失
  },
  showIcon: {
    type: Boolean,
    default: true
  },
  modelValue: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:modelValue', 'close'])

const visible = ref(props.modelValue)
let timer = null

const hide = () => {
  visible.value = false
  emit('update:modelValue', false)
  emit('close')
}

const show = () => {
  visible.value = true
  if (timer) clearTimeout(timer)
  if (props.duration > 0) {
    timer = setTimeout(hide, props.duration)
  }
}

watch(() => props.modelValue, (val) => {
  if (val) {
    show()
  } else {
    visible.value = false
  }
})

onMounted(() => {
  if (props.modelValue) {
    show()
  }
})

defineExpose({ show, hide })
</script>

<style lang="scss" scoped>
@import '@/styles/variables.scss';

.g-toast {
  position: fixed;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-width: 200rpx;
  max-width: 80%;
  padding: $spacing-lg $spacing-xl;
  background: rgba($gray-900, 0.85);
  border-radius: $radius-card;
  z-index: 2000;
  animation: fadeIn 0.2s ease;
  
  &--success {
    .g-toast__icon {
      color: $success-green;
    }
  }
  
  &--warning {
    .g-toast__icon {
      color: $warning-orange;
    }
  }
  
  &--error {
    .g-toast__icon {
      color: $error-red;
    }
  }
  
  &--info {
    .g-toast__icon {
      color: $white;
    }
  }
  
  &__icon {
    width: 80rpx;
    height: 80rpx;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 48rpx;
    margin-bottom: $spacing-sm;
  }
  
  &__text {
    font-size: $font-body;
    color: $white;
    text-align: center;
    line-height: $line-height-body;
  }
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translate(-50%, -50%) scale(0.9);
  }
  to {
    opacity: 1;
    transform: translate(-50%, -50%) scale(1);
  }
}
</style>
