<template>
  <view class="page">
    <!-- Header -->
    <view class="header">
      <text class="header-title">智能查询</text>
      <text class="header-subtitle">用自然语言提问，AI帮你找答案</text>
    </view>
    
    <!-- Chat History -->
    <scroll-view 
      class="chat-container" 
      scroll-y 
      :scroll-into-view="scrollToView"
      scroll-with-animation
    >
      <!-- Welcome Message -->
      <view v-if="messages.length === 0" class="welcome-section">
        <text class="welcome-icon">🤖</text>
        <text class="welcome-title">你好！我是AI助手</text>
        <text class="welcome-text">你可以问我关于礼金往来的任何问题</text>
        
        <view class="example-questions">
          <text class="example-title">试试这些问题：</text>
          <view 
            v-for="(example, index) in exampleQuestions" 
            :key="index"
            class="example-item"
            @click="askQuestion(example)"
          >
            <text class="example-icon">💬</text>
            <text class="example-text">{{ example }}</text>
          </view>
        </view>
      </view>
      
      <!-- Messages -->
      <view v-for="(msg, index) in messages" :key="index" :id="'msg-' + index">
        <!-- User Message -->
        <view v-if="msg.role === 'user'" class="message-wrapper user">
          <view class="message user-message">
            <text class="message-text">{{ msg.content }}</text>
          </view>
          <view class="message-avatar user-avatar">
            <text>我</text>
          </view>
        </view>
        
        <!-- AI Message -->
        <view v-else class="message-wrapper ai">
          <view class="message-avatar ai-avatar">
            <text>AI</text>
          </view>
          <view class="message ai-message">
            <text class="message-text">{{ msg.content }}</text>
            
            <!-- View Details Button -->
            <view 
              v-if="msg.hasDetails" 
              class="detail-button"
              @click="viewDetails(msg)"
            >
              <text class="detail-text">查看明细</text>
              <text class="detail-arrow">›</text>
            </view>
            
            <!-- Loading State -->
            <view v-if="msg.loading" class="message-loading">
              <view class="loading-dot"></view>
              <view class="loading-dot"></view>
              <view class="loading-dot"></view>
            </view>
          </view>
        </view>
      </view>
      
      <!-- Typing Indicator -->
      <view v-if="isTyping" class="message-wrapper ai" id="typing">
        <view class="message-avatar ai-avatar">
          <text>AI</text>
        </view>
        <view class="message ai-message typing">
          <view class="typing-indicator">
            <view class="typing-dot"></view>
            <view class="typing-dot"></view>
            <view class="typing-dot"></view>
          </view>
        </view>
      </view>
    </scroll-view>
    
    <!-- Input Area -->
    <view class="input-area">
      <view class="input-container">
        <input 
          class="input-field"
          v-model="inputText"
          placeholder="你可以问：'我去年随出去多少礼金？'"
          :disabled="isTyping"
          @confirm="sendMessage"
        />
        <view 
          class="send-button" 
          :class="{ active: inputText.trim(), disabled: isTyping }"
          @click="sendMessage"
        >
          <text class="send-icon">{{ isTyping ? '...' : '发送' }}</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed, nextTick } from 'vue'
import { post } from '@/api/request'

// State
const inputText = ref('')
const messages = ref([])
const isTyping = ref(false)
const scrollToView = ref('')

const exampleQuestions = [
  '我去年随出去多少礼金？',
  '张三和我的人情账怎么样？',
  '今年收到的礼金有多少？',
  '最近一个月的礼金往来',
  '结婚事件我送出去多少？'
]

// Methods
const askQuestion = (question) => {
  inputText.value = question
  sendMessage()
}

const sendMessage = async () => {
  const text = inputText.value.trim()
  if (!text || isTyping.value) return
  
  // Add user message
  messages.value.push({
    role: 'user',
    content: text,
    timestamp: new Date()
  })
  
  inputText.value = ''
  isTyping.value = true
  
  // Scroll to bottom
  await nextTick()
  scrollToView.value = 'typing'
  
  try {
    const response = await post('/ai/query', {
      question: text,
      context: messages.value.slice(-5) // Send last 5 messages for context
    })
    
    // Add AI response
    messages.value.push({
      role: 'assistant',
      content: response.answer || '抱歉，我没有理解你的问题，请换个方式问问看。',
      hasDetails: response.has_details || false,
      filters: response.filters || null,
      timestamp: new Date()
    })
  } catch (error) {
    console.error('Query failed:', error)
    
    // Add error message
    messages.value.push({
      role: 'assistant',
      content: '抱歉，查询出错了，请稍后再试。',
      hasDetails: false,
      timestamp: new Date()
    })
  } finally {
    isTyping.value = false
    
    // Scroll to bottom
    await nextTick()
    scrollToView.value = 'msg-' + (messages.value.length - 1)
  }
}

const viewDetails = (msg) => {
  if (!msg.filters) {
    uni.navigateTo({
      url: '/pages/records/index'
    })
    return
  }
  
  // Build query string from filters
  const params = new URLSearchParams()
  if (msg.filters.contact_name) params.append('contact', msg.filters.contact_name)
  if (msg.filters.event_type) params.append('event', msg.filters.event_type)
  if (msg.filters.direction) params.append('direction', msg.filters.direction)
  if (msg.filters.start_date) params.append('start', msg.filters.start_date)
  if (msg.filters.end_date) params.append('end', msg.filters.end_date)
  
  uni.navigateTo({
    url: `/pages/records/index?${params.toString()}`
  })
}
</script>

<style lang="scss" scoped>
@import '@/styles/variables.scss';

.page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: $gray-050;
}

// Header
.header {
  background: $white;
  padding: $spacing-lg $spacing-page;
  border-bottom: 2rpx solid $gray-100;
}

.header-title {
  display: block;
  font-size: $font-h2;
  font-weight: $font-weight-semibold;
  color: $gray-900;
  margin-bottom: $spacing-xs;
}

.header-subtitle {
  display: block;
  font-size: $font-caption;
  color: $gray-500;
}

// Chat Container
.chat-container {
  flex: 1;
  padding: $spacing-page;
  overflow-y: auto;
}

// Welcome Section
.welcome-section {
  @include flex-center;
  flex-direction: column;
  padding: $spacing-xxl 0;
  text-align: center;
}

.welcome-icon {
  font-size: 120rpx;
  margin-bottom: $spacing-lg;
}

.welcome-title {
  font-size: $font-h2;
  font-weight: $font-weight-semibold;
  color: $gray-900;
  margin-bottom: $spacing-sm;
}

.welcome-text {
  font-size: $font-body;
  color: $gray-600;
  margin-bottom: $spacing-xl;
}

.example-questions {
  width: 100%;
  margin-top: $spacing-lg;
}

.example-title {
  display: block;
  font-size: $font-caption;
  color: $gray-500;
  margin-bottom: $spacing-md;
  text-align: left;
}

.example-item {
  display: flex;
  align-items: center;
  gap: $spacing-sm;
  padding: $spacing-md;
  background: $white;
  border-radius: $radius-card;
  margin-bottom: $spacing-sm;
  box-shadow: $shadow-card;
  
  &:active {
    background: $gray-050;
  }
}

.example-icon {
  font-size: $font-h3;
}

.example-text {
  font-size: $font-body;
  color: $gray-700;
}

// Messages
.message-wrapper {
  display: flex;
  margin-bottom: $spacing-lg;
  
  &.user {
    justify-content: flex-end;
  }
  
  &.ai {
    justify-content: flex-start;
  }
}

.message-avatar {
  width: 64rpx;
  height: 64rpx;
  border-radius: 50%;
  @include flex-center;
  font-size: $font-caption;
  font-weight: $font-weight-medium;
  flex-shrink: 0;
  
  &.user-avatar {
    background: $brand-gradient;
    color: $white;
    margin-left: $spacing-sm;
  }
  
  &.ai-avatar {
    background: $gray-200;
    color: $gray-700;
    margin-right: $spacing-sm;
  }
}

.message {
  max-width: 70%;
  padding: $spacing-md $spacing-lg;
  border-radius: $radius-card;
  
  &.user-message {
    background: $brand-red;
    color: $white;
    border-bottom-right-radius: $spacing-xs;
  }
  
  &.ai-message {
    background: $white;
    color: $gray-900;
    border-bottom-left-radius: $spacing-xs;
    box-shadow: $shadow-card;
    
    &.typing {
      padding: $spacing-lg;
    }
  }
}

.message-text {
  font-size: $font-body;
  line-height: 1.6;
  word-wrap: break-word;
}

.detail-button {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: $spacing-md;
  padding: $spacing-sm $spacing-md;
  background: rgba($brand-red, 0.05);
  border-radius: $radius-md;
  border: 2rpx solid rgba($brand-red, 0.2);
  
  &:active {
    background: rgba($brand-red, 0.1);
  }
}

.detail-text {
  font-size: $font-caption;
  color: $brand-red;
  font-weight: $font-weight-medium;
}

.detail-arrow {
  font-size: $font-h3;
  color: $brand-red;
}

// Typing Indicator
.typing-indicator {
  display: flex;
  gap: $spacing-xs;
}

.typing-dot {
  width: 12rpx;
  height: 12rpx;
  background: $gray-400;
  border-radius: 50%;
  animation: typing 1.4s infinite;
  
  &:nth-child(2) {
    animation-delay: 0.2s;
  }
  
  &:nth-child(3) {
    animation-delay: 0.4s;
  }
}

@keyframes typing {
  0%, 60%, 100% {
    transform: translateY(0);
    opacity: 0.7;
  }
  30% {
    transform: translateY(-10rpx);
    opacity: 1;
  }
}

// Input Area
.input-area {
  background: $white;
  padding: $spacing-md $spacing-page;
  padding-bottom: calc(#{$spacing-md} + env(safe-area-inset-bottom));
  border-top: 2rpx solid $gray-100;
}

.input-container {
  display: flex;
  align-items: center;
  gap: $spacing-sm;
}

.input-field {
  flex: 1;
  height: 80rpx;
  background: $gray-050;
  border: 2rpx solid $gray-200;
  border-radius: $radius-button;
  padding: 0 $spacing-lg;
  font-size: $font-body;
  color: $gray-900;
  
  &:focus {
    border-color: $brand-red;
  }
  
  &:disabled {
    opacity: 0.6;
  }
}

.send-button {
  width: 120rpx;
  height: 80rpx;
  @include flex-center;
  background: $gray-300;
  border-radius: $radius-button;
  transition: all $transition-fast;
  
  &.active {
    background: $brand-red;
    
    .send-icon {
      color: $white;
    }
  }
  
  &.disabled {
    opacity: 0.6;
  }
  
  &:active:not(.disabled) {
    opacity: 0.85;
  }
}

.send-icon {
  font-size: $font-body;
  font-weight: $font-weight-medium;
  color: $gray-500;
}
</style>
