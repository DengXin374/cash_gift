<template>
  <view class="page">
    <!-- Contact Header -->
    <view class="header-card">
      <view class="contact-avatar">
        <text class="avatar-text">{{ contact.name?.charAt(0) || '?' }}</text>
      </view>
      <text class="contact-name">{{ contact.name }}</text>
      <view v-if="contact.relation_type" class="relation-tag">
        <text class="tag-text">{{ contact.relation_type }}</text>
      </view>
    </view>
    
    <!-- Balance Card -->
    <view class="balance-card">
      <view class="balance-item">
        <text class="balance-label">总收入</text>
        <text class="balance-value income">+¥{{ formatAmount(contact.total_income) }}</text>
      </view>
      <view class="balance-divider"></view>
      <view class="balance-item">
        <text class="balance-label">总支出</text>
        <text class="balance-value expense">-¥{{ formatAmount(contact.total_expense) }}</text>
      </view>
      <view class="balance-divider"></view>
      <view class="balance-item">
        <text class="balance-label">净余额</text>
        <text 
          class="balance-value"
          :class="contact.net_balance >= 0 ? 'income' : 'expense'"
        >
          {{ contact.net_balance >= 0 ? '+' : '' }}¥{{ formatAmount(Math.abs(contact.net_balance)) }}
        </text>
      </view>
    </view>
    
    <!-- Actions -->
    <view class="actions-card">
      <view class="action-button" @click="editContact">
        <text class="action-icon">✏️</text>
        <text class="action-text">编辑信息</text>
      </view>
      <view class="action-button" @click="mergeContact">
        <text class="action-icon">🔗</text>
        <text class="action-text">合并联系人</text>
      </view>
    </view>
    
    <!-- Records List -->
    <view class="records-section">
      <view class="section-header">
        <text class="section-title">往来记录</text>
        <text class="section-count">{{ records.length }}笔</text>
      </view>
      
      <view v-if="records.length > 0" class="records-list">
        <view 
          v-for="record in records" 
          :key="record.id"
          class="record-item"
          @click="goToRecordDetail(record.id)"
        >
          <view class="record-left">
            <text class="record-event">{{ record.event_type }}</text>
            <text class="record-date">{{ formatDate(record.event_date) }}</text>
          </view>
          <text 
            class="record-amount"
            :class="record.direction === 1 ? 'income' : 'expense'"
          >
            {{ record.direction === 1 ? '+' : '-' }}¥{{ formatAmount(record.amount) }}
          </text>
        </view>
      </view>
      
      <view v-else class="empty-records">
        <text class="empty-text">暂无往来记录</text>
      </view>
    </view>
    
    <!-- Edit Modal -->
    <view v-if="showEditModal" class="modal-overlay" @click="closeEditModal">
      <view class="modal-content" @click.stop>
        <view class="modal-header">
          <text class="modal-title">编辑联系人</text>
          <text class="modal-close" @click="closeEditModal">×</text>
        </view>
        <view class="modal-body">
          <view class="form-field">
            <text class="field-label">姓名</text>
            <input 
              class="field-input"
              v-model="editForm.name"
              placeholder="请输入姓名"
            />
          </view>
          <view class="form-field">
            <text class="field-label">关系类型</text>
            <picker mode="selector" :range="relationTypes" @change="e => editForm.relation_type = relationTypes[e.detail.value]">
              <view class="picker-value">
                <text>{{ editForm.relation_type || '请选择' }}</text>
                <text class="picker-arrow">›</text>
              </view>
            </picker>
          </view>
          <view class="form-field">
            <text class="field-label">电话</text>
            <input 
              class="field-input"
              v-model="editForm.phone"
              type="number"
              placeholder="选填"
            />
          </view>
          <view class="form-field">
            <text class="field-label">备注</text>
            <textarea 
              class="field-textarea"
              v-model="editForm.note"
              placeholder="选填"
              maxlength="200"
            />
          </view>
        </view>
        <view class="modal-footer">
          <GButton type="secondary" @click="closeEditModal">取消</GButton>
          <GButton type="primary" @click="saveEdit">保存</GButton>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { useContactsStore } from '@/store/contacts'
import { get, put } from '@/api/request'
import GButton from '@/components/GButton.vue'

const contactsStore = useContactsStore()

const contactId = ref(null)
const contact = ref({})
const records = ref([])
const showEditModal = ref(false)
const editForm = reactive({
  name: '',
  relation_type: '',
  phone: '',
  note: ''
})

const relationTypes = ['亲戚', '同事', '同学', '朋友', '邻居', '其他']

// Methods
const formatAmount = (amount) => {
  return Math.abs(amount || 0).toLocaleString()
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return `${date.getFullYear()}/${date.getMonth() + 1}/${date.getDate()}`
}

const editContact = () => {
  Object.assign(editForm, {
    name: contact.value.name || '',
    relation_type: contact.value.relation_type || '',
    phone: contact.value.phone || '',
    note: contact.value.note || ''
  })
  showEditModal.value = true
}

const closeEditModal = () => {
  showEditModal.value = false
}

const saveEdit = async () => {
  try {
    await put(`/contacts/${contactId.value}`, editForm)
    
    uni.showToast({
      title: '保存成功',
      icon: 'success'
    })
    
    closeEditModal()
    await fetchContactDetail()
  } catch (error) {
    console.error('Save failed:', error)
    uni.showToast({
      title: '保存失败',
      icon: 'none'
    })
  }
}

const mergeContact = () => {
  uni.showModal({
    title: '合并联系人',
    content: '此功能将在后续版本中提供',
    showCancel: false
  })
}

const goToRecordDetail = (id) => {
  uni.navigateTo({
    url: `/pages/records/detail?id=${id}`
  })
}

const fetchContactDetail = async () => {
  try {
    const res = await get(`/contacts/${contactId.value}`)
    contact.value = res
    records.value = res.records || []
  } catch (error) {
    console.error('Fetch contact failed:', error)
    uni.showToast({
      title: '加载失败',
      icon: 'none'
    })
  }
}

// Lifecycle
onLoad((options) => {
  if (options.id) {
    contactId.value = parseInt(options.id)
    fetchContactDetail()
  }
})
</script>

<style lang="scss" scoped>
@import '@/styles/variables.scss';

.page {
  min-height: 100vh;
  background: $gray-050;
  padding: $spacing-page;
  padding-bottom: calc(#{$spacing-page} + env(safe-area-inset-bottom));
}

// Header Card
.header-card {
  @include card-style;
  @include flex-center;
  flex-direction: column;
  padding: $spacing-xl;
  margin-bottom: $spacing-lg;
}

.contact-avatar {
  width: 120rpx;
  height: 120rpx;
  border-radius: 50%;
  background: $brand-gradient;
  @include flex-center;
  margin-bottom: $spacing-lg;
}

.avatar-text {
  font-size: 60rpx;
  font-weight: $font-weight-bold;
  color: $white;
}

.contact-name {
  font-size: $font-h1;
  font-weight: $font-weight-semibold;
  color: $gray-900;
  margin-bottom: $spacing-sm;
}

.relation-tag {
  padding: $spacing-xs $spacing-md;
  background: $gray-100;
  border-radius: $radius-tag;
}

.tag-text {
  font-size: $font-caption;
  color: $gray-600;
}

// Balance Card
.balance-card {
  @include card-style;
  display: flex;
  align-items: center;
  margin-bottom: $spacing-lg;
}

.balance-item {
  flex: 1;
  @include flex-center;
  flex-direction: column;
  gap: $spacing-xs;
}

.balance-divider {
  width: 2rpx;
  height: 60rpx;
  background: $gray-200;
}

.balance-label {
  font-size: $font-caption;
  color: $gray-600;
}

.balance-value {
  font-size: $font-h3;
  font-weight: $font-weight-semibold;
  
  &.income {
    color: $income-green;
  }
  
  &.expense {
    color: $expense-red;
  }
}

// Actions Card
.actions-card {
  @include card-style;
  display: flex;
  gap: $spacing-md;
  margin-bottom: $spacing-lg;
}

.action-button {
  flex: 1;
  @include flex-center;
  flex-direction: column;
  gap: $spacing-sm;
  padding: $spacing-lg 0;
  background: $gray-050;
  border-radius: $radius-md;
  
  &:active {
    background: $gray-100;
  }
}

.action-icon {
  font-size: 48rpx;
}

.action-text {
  font-size: $font-caption;
  color: $gray-700;
}

// Records Section
.records-section {
  @include card-style;
}

.section-header {
  @include flex-between;
  margin-bottom: $spacing-lg;
}

.section-title {
  font-size: $font-h3;
  font-weight: $font-weight-medium;
  color: $gray-900;
}

.section-count {
  font-size: $font-caption;
  color: $gray-500;
}

.records-list {
  display: flex;
  flex-direction: column;
  gap: $spacing-md;
}

.record-item {
  @include flex-between;
  padding: $spacing-md;
  background: $gray-050;
  border-radius: $radius-md;
  
  &:active {
    background: $gray-100;
  }
}

.record-left {
  display: flex;
  flex-direction: column;
  gap: $spacing-xs;
}

.record-event {
  font-size: $font-body;
  color: $gray-800;
}

.record-date {
  font-size: $font-caption;
  color: $gray-500;
}

.record-amount {
  font-size: $font-h3;
  font-weight: $font-weight-semibold;
  
  &.income {
    color: $income-green;
  }
  
  &.expense {
    color: $expense-red;
  }
}

.empty-records {
  @include flex-center;
  padding: $spacing-xxl;
}

.empty-text {
  font-size: $font-body;
  color: $gray-500;
}

// Modal
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  @include flex-center;
  z-index: 1000;
}

.modal-content {
  width: 90%;
  max-width: 600rpx;
  background: $white;
  border-radius: $radius-card;
  overflow: hidden;
  max-height: 80vh;
}

.modal-header {
  @include flex-between;
  padding: $spacing-lg;
  border-bottom: 2rpx solid $gray-100;
}

.modal-title {
  font-size: $font-h3;
  font-weight: $font-weight-medium;
  color: $gray-900;
}

.modal-close {
  font-size: $font-h1;
  color: $gray-500;
  padding: $spacing-sm;
  margin: -$spacing-sm;
}

.modal-body {
  padding: $spacing-lg;
  max-height: 60vh;
  overflow-y: auto;
}

.form-field {
  margin-bottom: $spacing-lg;
  
  &:last-child {
    margin-bottom: 0;
  }
}

.field-label {
  display: block;
  font-size: $font-caption;
  color: $gray-600;
  margin-bottom: $spacing-sm;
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

.field-textarea {
  width: 100%;
  min-height: 120rpx;
  border: 2rpx solid $gray-200;
  border-radius: $radius-input;
  padding: $spacing-md;
  font-size: $font-body;
  color: $gray-900;
  
  &:focus {
    border-color: $brand-red;
  }
}

.picker-value {
  @include flex-between;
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

.modal-footer {
  display: flex;
  gap: $spacing-md;
  padding: $spacing-lg;
  border-top: 2rpx solid $gray-100;
  
  :deep(.g-button) {
    flex: 1;
  }
}
</style>
