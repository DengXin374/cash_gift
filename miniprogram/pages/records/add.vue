<template>
  <view class="page">
    <!-- Mode Tabs -->
    <view class="mode-tabs">
      <view 
        class="mode-tab" 
        :class="{ active: mode === 'ai' }"
        @click="mode = 'ai'"
      >智能录入</view>
      <view 
        class="mode-tab" 
        :class="{ active: mode === 'manual' }"
        @click="mode = 'manual'"
      >手动录入</view>
    </view>
    
    <!-- AI Mode -->
    <view v-if="mode === 'ai'" class="ai-mode">
      <!-- Input Section -->
      <view v-if="!parsedResult" class="input-section">
        <view class="input-card">
          <textarea
            class="nl-textarea"
            :class="{ focused: inputFocused, error: inputError }"
            v-model="inputText"
            placeholder="用一句话描述：比如『昨天给张三结婚随了500元』"
            :maxlength="500"
            :auto-height="true"
            @focus="inputFocused = true"
            @blur="inputFocused = false"
          />
          <view class="input-footer">
            <view class="voice-btn" @click="startVoiceInput">
              <text class="voice-emoji">🎤</text>
              <text>语音输入</text>
            </view>
            <text class="char-count">{{ inputText.length }}/500</text>
          </view>
        </view>
        
        <view v-if="inputError" class="error-hint">
          <text>{{ inputError }}</text>
        </view>
        
        <view class="tips-card">
          <text class="tips-title">💡 输入示例</text>
          <view class="tips-list">
            <text class="tip-item" @click="fillExample('昨天给张三结婚随了500元')">昨天给张三结婚随了500元</text>
            <text class="tip-item" @click="fillExample('收到李四满月礼金1000')">收到李四满月礼金1000</text>
            <text class="tip-item" @click="fillExample('上周王五乔迁送了800块')">上周王五乔迁送了800块</text>
          </view>
        </view>
        
        <GButton 
          type="primary" 
          block 
          :loading="parsing" 
          :disabled="!inputText.trim()"
          @click="parseInput"
        >
          {{ parsing ? '解析中...' : '解析并确认' }}
        </GButton>
      </view>
      
      <!-- Parsed Result Section -->
      <view v-else class="result-section">
        <view class="result-header">
          <text class="result-emoji">✅</text>
          <text class="result-title">我们识别到一条人情记录，请确认</text>
        </view>
        
        <view class="result-card">
          <view class="result-field" :class="{ error: missingFields.includes('contact_name') }">
            <text class="field-label">姓名</text>
            <input 
              class="field-input"
              v-model="parsedResult.contact_name"
              placeholder="请输入姓名"
              @focus="focusField('contact_name')"
            />
            <text v-if="missingFields.includes('contact_name')" class="field-error">必填</text>
          </view>
          
          <view class="result-field">
            <text class="field-label">收/支</text>
            <view class="direction-options">
              <view 
                class="direction-option income"
                :class="{ active: parsedResult.direction === 1 }"
                @click="parsedResult.direction = 1"
              >收入</view>
              <view 
                class="direction-option expense"
                :class="{ active: parsedResult.direction === -1 }"
                @click="parsedResult.direction = -1"
              >支出</view>
            </view>
          </view>
          
          <view class="result-field" :class="{ error: missingFields.includes('amount') }">
            <text class="field-label">金额</text>
            <view class="amount-input-wrapper">
              <text class="amount-prefix">¥</text>
              <input 
                class="field-input amount-input"
                type="digit"
                v-model="parsedResult.amount"
                placeholder="0.00"
                @focus="focusField('amount')"
              />
            </view>
            <text v-if="missingFields.includes('amount')" class="field-error">必填</text>
          </view>
          
          <view class="result-field">
            <text class="field-label">事件类型</text>
            <picker mode="selector" :range="eventTypes" @change="e => parsedResult.event_type = eventTypes[e.detail.value]">
              <view class="picker-value">
                <text>{{ parsedResult.event_type || '请选择' }}</text>
                <text class="picker-arrow">›</text>
              </view>
            </picker>
          </view>
          
          <view class="result-field">
            <text class="field-label">日期</text>
            <picker mode="date" :value="parsedResult.event_date" @change="e => parsedResult.event_date = e.detail.value">
              <view class="picker-value">
                <text>{{ parsedResult.event_date || '请选择' }}</text>
                <text class="picker-arrow">›</text>
              </view>
            </picker>
          </view>
          
          <view class="result-field">
            <text class="field-label">备注</text>
            <input 
              class="field-input"
              v-model="parsedResult.remark"
              placeholder="选填"
            />
          </view>
        </view>
        
        <view class="result-actions">
          <GButton type="secondary" @click="resetParsed">返回修改</GButton>
          <GButton type="primary" :loading="saving" @click="saveRecord">确认保存</GButton>
        </view>
      </view>
    </view>
    
    <!-- Manual Mode -->
    <view v-else class="manual-mode">
      <view class="form-card">
        <view class="form-field">
          <text class="field-label required">姓名</text>
          <input 
            class="field-input"
            v-model="manualForm.contact_name"
            placeholder="请输入姓名"
          />
        </view>
        
        <view class="form-field">
          <text class="field-label required">收/支</text>
          <view class="direction-options">
            <view 
              class="direction-option income"
              :class="{ active: manualForm.direction === 1 }"
              @click="manualForm.direction = 1"
            >收入</view>
            <view 
              class="direction-option expense"
              :class="{ active: manualForm.direction === -1 }"
              @click="manualForm.direction = -1"
            >支出</view>
          </view>
        </view>
        
        <view class="form-field">
          <text class="field-label required">金额</text>
          <view class="amount-input-wrapper">
            <text class="amount-prefix">¥</text>
            <input 
              class="field-input amount-input"
              type="digit"
              v-model="manualForm.amount"
              placeholder="0.00"
            />
          </view>
        </view>
        
        <view class="form-field">
          <text class="field-label required">事件类型</text>
          <picker mode="selector" :range="eventTypes" @change="e => manualForm.event_type = eventTypes[e.detail.value]">
            <view class="picker-value">
              <text>{{ manualForm.event_type || '请选择' }}</text>
              <text class="picker-arrow">›</text>
            </view>
          </picker>
        </view>
        
        <view class="form-field">
          <text class="field-label required">日期</text>
          <picker mode="date" :value="manualForm.event_date" @change="e => manualForm.event_date = e.detail.value">
            <view class="picker-value">
              <text>{{ manualForm.event_date || '请选择' }}</text>
              <text class="picker-arrow">›</text>
            </view>
          </picker>
        </view>
        
        <view class="form-field">
          <text class="field-label">备注</text>
          <input 
            class="field-input"
            v-model="manualForm.remark"
            placeholder="选填"
          />
        </view>
      </view>
      
      <GButton 
        type="primary" 
        block 
        :loading="saving"
        :disabled="!isManualFormValid"
        @click="saveManualRecord"
      >
        保存记录
      </GButton>
    </view>
  </view>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { useRecordsStore } from '@/store/records'
import GButton from '@/components/GButton.vue'

const recordsStore = useRecordsStore()

const mode = ref('ai')
const inputText = ref('')
const inputFocused = ref(false)
const inputError = ref('')
const parsing = ref(false)
const saving = ref(false)
const parsedResult = ref(null)
const missingFields = ref([])

const eventTypes = ['结婚', '满月', '生日', '乔迁', '丧事', '升学', '其他']

const manualForm = reactive({
  contact_name: '',
  direction: -1,
  amount: '',
  event_type: '',
  event_date: new Date().toISOString().split('T')[0],
  remark: ''
})

const isManualFormValid = computed(() => {
  return manualForm.contact_name && 
         manualForm.amount && 
         parseFloat(manualForm.amount) > 0 &&
         manualForm.event_type &&
         manualForm.event_date
})

// Methods
const fillExample = (text) => {
  inputText.value = text
}

const startVoiceInput = () => {
  uni.authorize({
    scope: 'scope.record',
    success() {
      uni.showToast({
        title: '语音功能开发中',
        icon: 'none'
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

const parseInput = async () => {
  if (!inputText.value.trim()) {
    inputError.value = '请输入内容'
    return
  }
  
  inputError.value = ''
  parsing.value = true
  
  try {
    const result = await recordsStore.parseText(inputText.value)
    
    if (result.success && result.data) {
      parsedResult.value = {
        contact_name: result.data.contact_name || '',
        direction: result.data.direction || -1,
        amount: result.data.amount?.toString() || '',
        event_type: result.data.event_type || '',
        event_date: result.data.event_date || new Date().toISOString().split('T')[0],
        remark: result.data.remark || ''
      }
      
      // Check missing fields
      missingFields.value = result.missing_fields || []
      
      if (result.confidence < 0.8) {
        uni.showToast({
          title: '部分信息可能不准确，请核对',
          icon: 'none',
          duration: 2000
        })
      }
    } else {
      inputError.value = result.message || '解析失败，请检查输入'
    }
  } catch (error) {
    console.error('Parse failed:', error)
    inputError.value = '解析失败，请重试'
  } finally {
    parsing.value = false
  }
}

const focusField = (field) => {
  missingFields.value = missingFields.value.filter(f => f !== field)
}

const resetParsed = () => {
  parsedResult.value = null
  missingFields.value = []
}

const validateParsedResult = () => {
  const errors = []
  if (!parsedResult.value.contact_name) errors.push('contact_name')
  if (!parsedResult.value.amount || parseFloat(parsedResult.value.amount) <= 0) errors.push('amount')
  missingFields.value = errors
  return errors.length === 0
}

const saveRecord = async () => {
  if (!validateParsedResult()) {
    uni.showToast({
      title: '请填写必填项',
      icon: 'none'
    })
    return
  }
  
  saving.value = true
  
  try {
    await recordsStore.createRecord({
      contact_name: parsedResult.value.contact_name,
      direction: parsedResult.value.direction,
      amount: parseFloat(parsedResult.value.amount),
      event_type: parsedResult.value.event_type || '其他',
      event_date: parsedResult.value.event_date,
      remark: parsedResult.value.remark,
      channel: 'ai_text'
    })
    
    uni.showToast({
      title: '已记好 👍',
      icon: 'success'
    })
    
    setTimeout(() => {
      uni.navigateBack()
    }, 1500)
  } catch (error) {
    console.error('Save failed:', error)
    uni.showToast({
      title: '保存失败',
      icon: 'none'
    })
  } finally {
    saving.value = false
  }
}

const saveManualRecord = async () => {
  if (!isManualFormValid.value) return
  
  saving.value = true
  
  try {
    await recordsStore.createRecord({
      contact_name: manualForm.contact_name,
      direction: manualForm.direction,
      amount: parseFloat(manualForm.amount),
      event_type: manualForm.event_type,
      event_date: manualForm.event_date,
      remark: manualForm.remark,
      channel: 'manual'
    })
    
    uni.showToast({
      title: '已记好 👍',
      icon: 'success'
    })
    
    setTimeout(() => {
      uni.navigateBack()
    }, 1500)
  } catch (error) {
    console.error('Save failed:', error)
    uni.showToast({
      title: '保存失败',
      icon: 'none'
    })
  } finally {
    saving.value = false
  }
}
</script>

<style lang="scss" scoped>
@import '@/styles/variables.scss';

.page {
  min-height: 100vh;
  background: $gray-050;
  padding: $spacing-page;
  padding-bottom: calc(#{$spacing-page} + env(safe-area-inset-bottom));
}

// Mode Tabs
.mode-tabs {
  display: flex;
  background: $white;
  border-radius: $radius-card;
  padding: $spacing-xs;
  margin-bottom: $spacing-lg;
}

.mode-tab {
  flex: 1;
  height: 72rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: $font-body;
  color: $gray-600;
  border-radius: $radius-md;
  transition: all $transition-fast;
  
  &.active {
    background: $brand-red;
    color: $white;
    font-weight: $font-weight-medium;
  }
}

// AI Mode
.input-section {
  display: flex;
  flex-direction: column;
  gap: $spacing-lg;
}

.input-card {
  background: $white;
  border-radius: $radius-card;
  padding: $spacing-lg;
  box-shadow: $shadow-card;
}

.nl-textarea {
  width: 100%;
  min-height: 200rpx;
  font-size: $font-body;
  line-height: $line-height-body;
  color: $gray-900;
  border: 2rpx solid $gray-200;
  border-radius: $radius-input;
  padding: $spacing-md;
  transition: all $transition-fast;
  
  &.focused {
    border-color: $brand-red;
    box-shadow: $shadow-input-focus;
  }
  
  &.error {
    border-color: $error-red;
  }
}

.input-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: $spacing-md;
}

.voice-btn {
  display: flex;
  align-items: center;
  gap: $spacing-xs;
  padding: $spacing-sm $spacing-md;
  background: $gray-050;
  border-radius: $radius-button;
  font-size: $font-caption;
  color: $gray-600;
  
  &:active {
    background: $gray-100;
  }
}

.voice-emoji {
  font-size: 32rpx;
}

.char-count {
  font-size: $font-caption;
  color: $gray-500;
}

.error-hint {
  padding: $spacing-sm $spacing-md;
  background: rgba($error-red, 0.1);
  border-radius: $radius-md;
  font-size: $font-caption;
  color: $error-red;
}

.tips-card {
  background: $white;
  border-radius: $radius-card;
  padding: $spacing-lg;
  box-shadow: $shadow-card;
}

.tips-title {
  font-size: $font-body;
  font-weight: $font-weight-medium;
  color: $gray-700;
  margin-bottom: $spacing-md;
}

.tips-list {
  display: flex;
  flex-direction: column;
  gap: $spacing-sm;
}

.tip-item {
  font-size: $font-caption;
  color: $brand-red;
  padding: $spacing-sm;
  background: rgba($brand-red, 0.05);
  border-radius: $radius-md;
  
  &:active {
    background: rgba($brand-red, 0.1);
  }
}

// Result Section
.result-section {
  display: flex;
  flex-direction: column;
  gap: $spacing-lg;
}

.result-header {
  display: flex;
  align-items: center;
  gap: $spacing-sm;
  padding: $spacing-md;
  background: rgba($success-green, 0.1);
  border-radius: $radius-md;
}

.result-emoji {
  font-size: 40rpx;
}

.result-title {
  font-size: $font-body;
  color: $success-green;
}

.result-card {
  background: $white;
  border-radius: $radius-card;
  padding: $spacing-lg;
  box-shadow: $shadow-card;
}

.result-field, .form-field {
  margin-bottom: $spacing-lg;
  
  &:last-child {
    margin-bottom: 0;
  }
  
  &.error {
    .field-input {
      border-color: $error-red;
    }
  }
}

.field-label {
  display: block;
  font-size: $font-caption;
  color: $gray-600;
  margin-bottom: $spacing-sm;
  
  &.required::after {
    content: '*';
    color: $error-red;
    margin-left: $spacing-xs;
  }
}

.field-input {
  width: 100%;
  height: 80rpx;
  border: 2rpx solid $gray-200;
  border-radius: $radius-input;
  padding: 0 $spacing-md;
  font-size: $font-body;
  color: $gray-900;
  
  &:focus {
    border-color: $brand-red;
  }
}

.field-error {
  font-size: $font-caption;
  color: $error-red;
  margin-top: $spacing-xs;
}

.direction-options {
  display: flex;
  gap: $spacing-sm;
}

.direction-option {
  flex: 1;
  height: 80rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2rpx solid $gray-200;
  border-radius: $radius-input;
  font-size: $font-body;
  color: $gray-600;
  transition: all $transition-fast;
  
  &.income.active {
    background: rgba($income-green, 0.1);
    border-color: $income-green;
    color: $income-green;
  }
  
  &.expense.active {
    background: rgba($expense-red, 0.1);
    border-color: $expense-red;
    color: $expense-red;
  }
}

.amount-input-wrapper {
  display: flex;
  align-items: center;
  border: 2rpx solid $gray-200;
  border-radius: $radius-input;
  padding-left: $spacing-md;
  
  &:focus-within {
    border-color: $brand-red;
  }
}

.amount-prefix {
  font-size: $font-h3;
  color: $gray-500;
  margin-right: $spacing-xs;
}

.amount-input {
  border: none;
  padding-left: 0;
  
  &:focus {
    border: none;
  }
}

.picker-value {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 80rpx;
  border: 2rpx solid $gray-200;
  border-radius: $radius-input;
  padding: 0 $spacing-md;
  font-size: $font-body;
  color: $gray-900;
}

.picker-arrow {
  font-size: $font-h3;
  color: $gray-400;
}

.result-actions {
  display: flex;
  gap: $spacing-md;
  
  :deep(.g-button) {
    flex: 1;
  }
}

// Manual Mode
.manual-mode {
  display: flex;
  flex-direction: column;
  gap: $spacing-lg;
}

.form-card {
  background: $white;
  border-radius: $radius-card;
  padding: $spacing-lg;
  box-shadow: $shadow-card;
}
</style>
