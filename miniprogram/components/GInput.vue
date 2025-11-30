<template>
  <view class="g-input" :class="{ 'g-input--focused': focused, 'g-input--error': error, 'g-input--disabled': disabled }">
    <view v-if="label" class="g-input__label">{{ label }}</view>
    <view class="g-input__wrapper">
      <view v-if="$slots.prefix" class="g-input__prefix">
        <slot name="prefix" />
      </view>
      <input
        v-if="!textarea"
        class="g-input__field"
        :type="type"
        :value="modelValue"
        :placeholder="placeholder"
        :disabled="disabled"
        :maxlength="maxlength"
        :password="password"
        :focus="autoFocus"
        @input="handleInput"
        @focus="handleFocus"
        @blur="handleBlur"
        @confirm="$emit('confirm', $event)"
      />
      <textarea
        v-else
        class="g-input__field g-input__textarea"
        :value="modelValue"
        :placeholder="placeholder"
        :disabled="disabled"
        :maxlength="maxlength"
        :auto-height="autoHeight"
        :focus="autoFocus"
        @input="handleInput"
        @focus="handleFocus"
        @blur="handleBlur"
      />
      <view v-if="clearable && modelValue" class="g-input__clear" @click="handleClear">
        <text>×</text>
      </view>
      <view v-if="$slots.suffix" class="g-input__suffix">
        <slot name="suffix" />
      </view>
    </view>
    <view v-if="error && errorMessage" class="g-input__error">{{ errorMessage }}</view>
    <view v-else-if="hint" class="g-input__hint">{{ hint }}</view>
  </view>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({
  modelValue: {
    type: [String, Number],
    default: ''
  },
  type: {
    type: String,
    default: 'text'
  },
  placeholder: {
    type: String,
    default: ''
  },
  label: {
    type: String,
    default: ''
  },
  disabled: {
    type: Boolean,
    default: false
  },
  error: {
    type: Boolean,
    default: false
  },
  errorMessage: {
    type: String,
    default: ''
  },
  hint: {
    type: String,
    default: ''
  },
  maxlength: {
    type: Number,
    default: -1
  },
  clearable: {
    type: Boolean,
    default: false
  },
  password: {
    type: Boolean,
    default: false
  },
  textarea: {
    type: Boolean,
    default: false
  },
  autoHeight: {
    type: Boolean,
    default: false
  },
  autoFocus: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:modelValue', 'focus', 'blur', 'confirm', 'clear'])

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

const handleClear = () => {
  emit('update:modelValue', '')
  emit('clear')
}
</script>

<style lang="scss" scoped>
@import '@/styles/variables.scss';

.g-input {
  &__label {
    font-size: $font-body;
    color: $gray-700;
    margin-bottom: $spacing-sm;
  }
  
  &__wrapper {
    display: flex;
    align-items: center;
    height: $height-input;
    background: $gray-050;
    border: 2rpx solid $gray-200;
    border-radius: $radius-input;
    padding: 0 $spacing-lg;
    transition: border-color $transition-fast, box-shadow $transition-fast;
  }
  
  &--focused &__wrapper {
    border-color: $brand-red;
    box-shadow: $shadow-input-focus;
  }
  
  &--error &__wrapper {
    border-color: $error-red;
  }
  
  &--disabled &__wrapper {
    background: $gray-100;
    opacity: 0.6;
  }
  
  &__field {
    flex: 1;
    height: 100%;
    font-size: $font-body;
    color: $gray-900;
    background: transparent;
    
    &::placeholder {
      color: $gray-500;
    }
  }
  
  &__textarea {
    min-height: 240rpx;
    padding: $spacing-md 0;
    line-height: $line-height-body;
  }
  
  &__prefix,
  &__suffix {
    display: flex;
    align-items: center;
  }
  
  &__prefix {
    margin-right: $spacing-sm;
  }
  
  &__suffix {
    margin-left: $spacing-sm;
  }
  
  &__clear {
    width: 40rpx;
    height: 40rpx;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-left: $spacing-sm;
    color: $gray-500;
    font-size: 32rpx;
    
    &:active {
      color: $gray-700;
    }
  }
  
  &__error {
    font-size: $font-caption;
    color: $error-red;
    margin-top: $spacing-xs;
  }
  
  &__hint {
    font-size: $font-caption;
    color: $gray-500;
    margin-top: $spacing-xs;
  }
}
</style>
