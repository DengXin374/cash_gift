<template>
  <view class="nl-input" :class="{ 'nl-input--focused': focused, 'nl-input--error': error }">
    <textarea
      class="nl-input__textarea"
      :value="modelValue"
      :placeholder="placeholder"
      :maxlength="maxlength"
      :auto-height="true"
      :focus="autoFocus"
      @input="handleInput"
      @focus="handleFocus"
      @blur="handleBlur"
    />
    <view class="nl-input__footer">
      <view class="nl-input__voice" @click="handleVoice">
        <text class="voice-emoji">🎤</text>
        <text>语音输入</text>
      </view>
      <view class="nl-input__count" v-if="showCount">
        {{ modelValue?.length || 0 }}/{{ maxlength }}
      </view>
    </view>
    <view v-if="error && errorMessage" class="nl-input__error">{{ errorMessage }}</view>
  </view>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({
  modelValue: {
    type: String,
    default: ''
  },
  placeholder: {
    type: String,
    default: "用一句话描述：比如『昨天给张三结婚随了500元』"
  },
  maxlength: {
    type: Number,
    default: 500
  },
  error: {
    type: Boolean,
    default: false
  },
  errorMessage: {
    type: String,
    default: ''
  },
  showCount: {
    type: Boolean,
    default: true
  },
  autoFocus: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:modelValue', 'focus', 'blur', 'voice'])

const focused = ref(false)

const handleInput = (e) => {
  emit('update:modelValue', e.detail.value)
}

const handleFocus = (e) => {
  focused.value = true
  emit('focus', e)
}

const handleBlur = (e) => {
  focused.value = false
  emit('blur', e)
}

const handleVoice = () => {
  emit('voice')
  // 调用微信语音识别
  uni.authorize({
    scope: 'scope.record',
    success() {
      // 开始录音
      const recorderManager = uni.getRecorderManager()
      recorderManager.start({
        duration: 60000,
        format: 'mp3'
      })
    },
    fail() {
      uni.showToast({
        title: '请授权录音权限',
        icon: 'none'
      })
    }
  })
}
</script>

<style lang="scss" scoped>
@import '@/styles/variables.scss';

.nl-input {
  background: $white;
  border: 2rpx solid $gray-200;
  border-radius: $radius-card;
  padding: $spacing-lg;
  transition: border-color $transition-fast, box-shadow $transition-fast;
  
  &--focused {
    border-color: $brand-red;
    box-shadow: $shadow-input-focus;
  }
  
  &--error {
    border-color: $error-red;
  }
  
  &__textarea {
    width: 100%;
    min-height: 200rpx;
    font-size: $font-body;
    line-height: $line-height-body;
    color: $gray-900;
    
    &::placeholder {
      color: $gray-500;
    }
  }
  
  &__footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top: $spacing-md;
    padding-top: $spacing-md;
    border-top: 2rpx solid $gray-100;
  }
  
  &__voice {
    display: flex;
    align-items: center;
    gap: $spacing-xs;
    color: $gray-600;
    font-size: $font-caption;
    padding: $spacing-sm $spacing-md;
    background: $gray-050;
    border-radius: $radius-button;
    
    .voice-emoji {
      font-size: 32rpx;
    }
    
    &:active {
      background: $gray-100;
    }
  }
  
  &__count {
    font-size: $font-caption;
    color: $gray-500;
  }
  
  &__error {
    font-size: $font-caption;
    color: $error-red;
    margin-top: $spacing-sm;
  }
}
</style>
