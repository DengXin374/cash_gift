<template>
  <view class="page">
    <!-- Loading State -->
    <view v-if="loading" class="loading-state">
      <GLoading text="加载中..." />
    </view>
    
    <!-- Content -->
    <view v-else-if="record" class="content">
      <!-- Header Card -->
      <view class="header-card" :class="record.direction === 1 ? 'income' : 'expense'">
        <view class="header-top">
          <view class="avatar">
            <text>{{ record.contact_name?.charAt(0) || '?' }}</text>
          </view>
          <view class="header-info">
            <text class="contact-name">{{ record.contact_name }}</text>
            <view class="header-meta">
              <GTag :type="record.direction === 1 ? 'income' : 'expense'">
                {{ record.direction === 1 ? '收入' : '支出' }}
              </GTag>
              <GTag>{{ record.event_type }}</GTag>
            </view>
          </view>
        </view>
        <view class="amount-display">
          <text class="amount-value">
            {{ record.direction === 1 ? '+' : '-' }}¥{{ formatAmount(record.amount) }}
          </text>
        </view>
      </view>
      
      <!-- Detail Card -->
      <view class="detail-card">
        <view class="detail-item">
          <text class="detail-label">日期</text>
          <text class="detail-value">{{ formatDate(record.event_date) }}</text>
        </view>
        <view class="detail-item">
          <text class="detail-label">事件类型</text>
          <text class="detail-value">{{ record.event_type }}</text>
        </view>
        <view class="detail-item">
          <text class="detail-label">录入方式</text>
          <text class="detail-value">{{ formatChannel(record.channel) }}</text>
        </view>
        <view class="detail-item" v-if="record.remark">
          <text class="detail-label">备注</text>
          <text class="detail-value">{{ record.remark }}</text>
        </view>
        <view class="detail-item">
          <text class="detail-label">创建时间</text>
          <text class="detail-value">{{ formatDateTime(record.created_at) }}</text>
        </view>
        <view class="detail-item" v-if="record.updated_at !== record.created_at">
          <text class="detail-label">更新时间</text>
          <text class="detail-value">{{ formatDateTime(record.updated_at) }}</text>
        </view>
      </view>
      
      <!-- Actions -->
      <view class="actions">
        <GButton type="secondary" block @click="goToEdit">编辑记录</GButton>
        <GButton type="text" class="delete-btn" @click="showDeleteConfirm = true">删除记录</GButton>
      </view>
    </view>
    
    <!-- Edit Modal -->
    <view v-if="showEditModal" class="edit-modal">
      <view class="modal-mask" @click="showEditModal = false"></view>
      <view class="modal-content">
        <view class="modal-header">
          <text class="modal-title">编辑记录</text>
          <text class="modal-close" @click="showEditModal = false">×</text>
        </view>
        
        <view class="modal-body">
          <view class="form-field">
            <text class="field-label">日期</text>
            <picker mode="date" :value="editForm.event_date" @change="e => editForm.event_date = e.detail.value">
              <view class="picker-value">
                <text>{{ editForm.event_date }}</text>
                <text class="picker-arrow">›</text>
              </view>
            </picker>
          </view>
          
          <view class="form-field">
            <text class="field-label">姓名</text>
            <input class="field-input" v-model="editForm.contact_name" placeholder="请输入姓名" />
          </view>
          
          <view class="form-field">
            <text class="field-label">事件类型</text>
            <picker mode="selector" :range="eventTypes" :value="eventTypes.indexOf(editForm.event_type)" @change="e => editForm.event_type = eventTypes[e.detail.value]">
              <view class="picker-value">
                <text>{{ editForm.event_type }}</text>
                <text class="picker-arrow">›</text>
              </view>
            </picker>
          </view>
          
          <view class="form-field">
            <text class="field-label">收/支</text>
            <view class="direction-options">
              <view 
                class="direction-option income"
                :class="{ active: editForm.direction === 1 }"
                @click="editForm.direction = 1"
              >收入</view>
              <view 
                class="direction-option expense"
                :class="{ active: editForm.direction === -1 }"
                @click="editForm.direction = -1"
              >支出</view>
            </view>
          </view>
          
          <view class="form-field">
            <text class="field-label">金额</text>
            <view class="amount-input-wrapper">
              <text class="amount-prefix">¥</text>
              <input class="field-input amount-input" type="digit" v-model="editForm.amount" placeholder="0.00" />
            </view>
          </view>
          
          <view class="form-field">
            <text class="field-label">备注</text>
            <input class="field-input" v-model="editForm.remark" placeholder="选填" />
          </view>
        </view>
        
        <view class="modal-footer">
          <GButton type="secondary" @click="showEditModal = false">取消</GButton>
          <GButton type="primary" :loading="saving" @click="saveEdit">保存</GButton>
        </view>
      </view>
    </view>
    
    <!-- Delete Confirm Dialog -->
    <ConfirmDialog
      v-model="showDeleteConfirm"
      title="删除记录"
      message="确定要删除这条记录吗？删除后无法恢复。"
      confirm-text="确认删除"
      :danger="true"
      @confirm="handleDelete"
    />
  </view>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { useRecordsStore } from '@/store/records'
import GLoading from '@/components/GLoading.vue'
import GButton from '@/components/GButton.vue'
import GTag from '@/components/GTag.vue'
import ConfirmDialog from '@/components/ConfirmDialog.vue'

const recordsStore = useRecordsStore()

const recordId = ref(null)
const record = ref(null)
const loading = ref(true)
const saving = ref(false)
const showEditModal = ref(false)
const showDeleteConfirm = ref(false)

const eventTypes = ['结婚', '满月', '生日', '乔迁', '丧事', '升学', '其他']

const editForm = reactive({
  event_date: '',
  contact_name: '',
  event_type: '',
  direction: -1,
  amount: '',
  remark: ''
})

// Methods
const formatAmount = (amount) => {
  return parseFloat(amount || 0).toLocaleString('zh-CN', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  })
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  const year = date.getFullYear()
  const month = date.getMonth() + 1
  const day = date.getDate()
  const weekDays = ['日', '一', '二', '三', '四', '五', '六']
  const weekDay = weekDays[date.getDay()]
  return `${year}年${month}月${day}日 周${weekDay}`
}

const formatDateTime = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const formatChannel = (channel) => {
  const channels = {
    manual: '手动录入',
    ai_text: '智能录入',
    ocr: '扫描导入',
    excel: 'Excel导入'
  }
  return channels[channel] || channel
}

const fetchRecord = async () => {
  if (!recordId.value) return
  
  loading.value = true
  
  try {
    const res = await recordsStore.fetchRecordById(recordId.value)
    record.value = res
  } catch (error) {
    console.error('Fetch record failed:', error)
    uni.showToast({
      title: '加载失败',
      icon: 'none'
    })
  } finally {
    loading.value = false
  }
}

const goToEdit = () => {
  // Initialize edit form with current values
  editForm.event_date = record.value.event_date
  editForm.contact_name = record.value.contact_name
  editForm.event_type = record.value.event_type
  editForm.direction = record.value.direction
  editForm.amount = record.value.amount?.toString()
  editForm.remark = record.value.remark || ''
  
  showEditModal.value = true
}

const saveEdit = async () => {
  if (!editForm.contact_name || !editForm.amount || parseFloat(editForm.amount) <= 0) {
    uni.showToast({
      title: '请填写必填项',
      icon: 'none'
    })
    return
  }
  
  saving.value = true
  
  try {
    await recordsStore.updateRecord(recordId.value, {
      event_date: editForm.event_date,
      contact_name: editForm.contact_name,
      event_type: editForm.event_type,
      direction: editForm.direction,
      amount: parseFloat(editForm.amount),
      remark: editForm.remark
    })
    
    // Update local record
    record.value = {
      ...record.value,
      ...editForm,
      amount: parseFloat(editForm.amount)
    }
    
    showEditModal.value = false
    
    uni.showToast({
      title: '保存成功',
      icon: 'success'
    })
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

const handleDelete = async () => {
  try {
    await recordsStore.deleteRecord(recordId.value)
    
    uni.showToast({
      title: '删除成功',
      icon: 'success'
    })
    
    setTimeout(() => {
      uni.navigateBack()
    }, 1500)
  } catch (error) {
    console.error('Delete failed:', error)
    uni.showToast({
      title: '删除失败',
      icon: 'none'
    })
  }
}

// Lifecycle
onLoad((options) => {
  recordId.value = options.id
})

onMounted(() => {
  fetchRecord()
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

.loading-state {
  display: flex;
  justify-content: center;
  padding: $spacing-xxl 0;
}

.content {
  display: flex;
  flex-direction: column;
  gap: $spacing-lg;
}

// Header Card
.header-card {
  border-radius: $radius-card;
  padding: $spacing-xl;
  box-shadow: $shadow-card;
  
  &.income {
    background: linear-gradient(135deg, $income-green, #2ECC71);
  }
  
  &.expense {
    background: $brand-gradient;
  }
}

.header-top {
  display: flex;
  align-items: center;
  gap: $spacing-md;
  margin-bottom: $spacing-lg;
}

.avatar {
  width: 100rpx;
  height: 100rpx;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  
  text {
    font-size: $font-h1;
    font-weight: $font-weight-bold;
    color: $white;
  }
}

.header-info {
  flex: 1;
}

.contact-name {
  font-size: $font-h2;
  font-weight: $font-weight-semibold;
  color: $white;
  margin-bottom: $spacing-xs;
}

.header-meta {
  display: flex;
  gap: $spacing-sm;
  
  :deep(.g-tag) {
    background: rgba(255, 255, 255, 0.2);
    color: $white;
  }
}

.amount-display {
  text-align: center;
}

.amount-value {
  font-size: 72rpx;
  font-weight: $font-weight-bold;
  color: $white;
}

// Detail Card
.detail-card {
  background: $white;
  border-radius: $radius-card;
  padding: $spacing-lg;
  box-shadow: $shadow-card;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: $spacing-md 0;
  
  &:not(:last-child) {
    border-bottom: 2rpx solid $gray-100;
  }
}

.detail-label {
  font-size: $font-body;
  color: $gray-500;
  flex-shrink: 0;
}

.detail-value {
  font-size: $font-body;
  color: $gray-900;
  text-align: right;
  flex: 1;
  margin-left: $spacing-lg;
}

// Actions
.actions {
  display: flex;
  flex-direction: column;
  gap: $spacing-md;
}

.delete-btn {
  color: $error-red !important;
}

// Edit Modal
.edit-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 1000;
}

.modal-mask {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
}

.modal-content {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: $white;
  border-radius: $radius-card $radius-card 0 0;
  max-height: 85vh;
  display: flex;
  flex-direction: column;
  animation: slideUp 0.3s ease;
}

@keyframes slideUp {
  from { transform: translateY(100%); }
  to { transform: translateY(0); }
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: $spacing-lg;
  border-bottom: 2rpx solid $gray-100;
}

.modal-title {
  font-size: $font-h3;
  font-weight: $font-weight-medium;
  color: $gray-900;
}

.modal-close {
  font-size: 48rpx;
  color: $gray-500;
  line-height: 1;
}

.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: $spacing-lg;
}

.form-field {
  margin-bottom: $spacing-lg;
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
}

.amount-prefix {
  font-size: $font-h3;
  color: $gray-500;
}

.amount-input {
  border: none;
  padding-left: $spacing-xs;
}

.modal-footer {
  display: flex;
  gap: $spacing-md;
  padding: $spacing-lg;
  border-top: 2rpx solid $gray-100;
  padding-bottom: calc(#{$spacing-lg} + env(safe-area-inset-bottom));
  
  :deep(.g-button) {
    flex: 1;
  }
}
</style>
