<template>
  <view class="page">
    <!-- Step 1: File Selection -->
    <view v-if="step === 'select'" class="select-section">
      <view class="guide-card">
        <text class="guide-icon-emoji">📊</text>
        <text class="guide-title">导入Excel</text>
        <text class="guide-desc">支持 .xlsx 和 .xls 格式的Excel文件</text>
      </view>
      
      <!-- File Selection Area -->
      <view class="file-area" @click="chooseFile">
        <view v-if="!selectedFile" class="file-placeholder">
          <text class="placeholder-icon-emoji">📁</text>
          <text class="placeholder-text">点击选择Excel文件</text>
          <text class="placeholder-hint">或从微信聊天记录中选择</text>
        </view>
        <view v-else class="file-selected">
          <text class="file-icon-emoji">📄</text>
          <view class="file-info">
            <text class="file-name">{{ selectedFile.name }}</text>
            <text class="file-size">{{ formatFileSize(selectedFile.size) }}</text>
          </view>
          <view class="file-change" @click.stop="chooseFile">
            <text>更换</text>
          </view>
        </view>
      </view>
      
      <!-- Template Download -->
      <view class="template-section">
        <text class="template-hint">不知道格式？</text>
        <view class="template-link" @click="downloadTemplate">
          <text class="link-text">下载导入模板</text>
          <text class="link-icon">↓</text>
        </view>
      </view>
      
      <!-- Event Settings -->
      <view class="settings-card">
        <view class="settings-title">默认设置（可选）</view>
        <view class="setting-item">
          <text class="setting-label">事件类型</text>
          <picker mode="selector" :range="eventTypes" @change="e => defaultEventType = eventTypes[e.detail.value]">
            <view class="picker-value">
              <text>{{ defaultEventType || '使用文件中的值' }}</text>
              <text class="picker-arrow">›</text>
            </view>
          </picker>
        </view>
        <view class="setting-item">
          <text class="setting-label">事件日期</text>
          <picker mode="date" :value="defaultEventDate" @change="e => defaultEventDate = e.detail.value">
            <view class="picker-value">
              <text>{{ defaultEventDate || '使用文件中的值' }}</text>
              <text class="picker-arrow">›</text>
            </view>
          </picker>
        </view>
      </view>
      
      <GButton 
        type="primary" 
        block 
        :disabled="!selectedFile"
        :loading="parsing"
        @click="parseFile"
      >
        {{ parsing ? '解析中...' : '开始解析' }}
      </GButton>
    </view>
    
    <!-- Step 2: Preview & Validation -->
    <view v-else-if="step === 'preview'" class="preview-section">
      <!-- Stats Header -->
      <view class="stats-header">
        <view class="stat-item success">
          <text class="stat-value">{{ validCount }}</text>
          <text class="stat-label">有效行</text>
        </view>
        <view class="stat-divider"></view>
        <view class="stat-item warning">
          <text class="stat-value">{{ invalidCount }}</text>
          <text class="stat-label">有问题</text>
        </view>
        <view class="stat-divider"></view>
        <view class="stat-item total">
          <text class="stat-value">{{ totalCount }}</text>
          <text class="stat-label">总计</text>
        </view>
      </view>
      
      <!-- Filter Tabs -->
      <view class="filter-tabs">
        <view 
          class="filter-tab" 
          :class="{ active: filterType === 'all' }"
          @click="filterType = 'all'"
        >
          全部 ({{ totalCount }})
        </view>
        <view 
          class="filter-tab" 
          :class="{ active: filterType === 'valid' }"
          @click="filterType = 'valid'"
        >
          有效 ({{ validCount }})
        </view>
        <view 
          class="filter-tab error" 
          :class="{ active: filterType === 'invalid' }"
          @click="filterType = 'invalid'"
        >
          有问题 ({{ invalidCount }})
        </view>
      </view>
      
      <!-- Records List -->
      <view class="records-list">
        <view 
          v-for="(row, index) in filteredRows" 
          :key="row.row_number"
          class="record-item"
          :class="{ 
            invalid: !row.is_valid, 
            selected: isRowSelected(row.row_number) 
          }"
          @click="toggleSelect(row.row_number)"
        >
          <view class="record-checkbox">
            <view 
              class="checkbox" 
              :class="{ 
                checked: isRowSelected(row.row_number),
                disabled: !row.is_valid 
              }"
            >
              <text v-if="isRowSelected(row.row_number)" class="check-icon">✓</text>
            </view>
          </view>
          <view class="record-content" @click.stop="editRow(index)">
            <view class="record-row-num">第 {{ row.row_number }} 行</view>
            <view class="record-main">
              <text class="record-name">{{ row.contact_name || '未填写姓名' }}</text>
              <text 
                class="record-amount" 
                :class="row.direction === 1 ? 'income' : 'expense'"
              >
                {{ row.direction === 1 ? '+' : '-' }}¥{{ row.amount || '0' }}
              </text>
            </view>
            <view class="record-sub">
              <text class="record-event">{{ row.event_type || '未填写事件' }}</text>
              <text class="record-date">{{ row.event_date || '未填写日期' }}</text>
            </view>
            <!-- Error Messages -->
            <view v-if="row.errors && row.errors.length > 0" class="record-errors">
              <view v-for="(error, errIdx) in row.errors" :key="errIdx" class="error-item">
                <text class="error-icon">⚠</text>
                <text class="error-text">{{ error }}</text>
              </view>
            </view>
          </view>
          <view class="record-edit" @click.stop="editRow(index)">
            <text class="edit-icon">›</text>
          </view>
        </view>
      </view>
      
      <!-- Empty State -->
      <view v-if="filteredRows.length === 0" class="empty-state">
        <text class="empty-icon-emoji">📋</text>
        <text class="empty-text">
          {{ filterType === 'invalid' ? '没有问题行，太棒了！' : '没有数据' }}
        </text>
      </view>
      
      <!-- Bottom Actions -->
      <view class="bottom-actions">
        <view class="action-row">
          <GButton 
            v-if="validCount > 0"
            type="text" 
            size="small"
            @click="toggleSelectAll"
          >
            {{ isAllSelected ? '取消全选' : '全选有效行' }}
          </GButton>
          <GButton 
            type="text" 
            size="small"
            @click="goBack"
          >
            重新选择文件
          </GButton>
        </view>
        <view class="action-buttons">
          <GButton 
            type="primary" 
            block
            :disabled="selectedValidCount === 0"
            :loading="importing"
            @click="confirmImport"
          >
            {{ importButtonText }}
          </GButton>
        </view>
      </view>
    </view>
    
    <!-- Edit Modal -->
    <view v-if="showEditModal" class="modal-overlay" @click="closeEditModal">
      <view class="modal-content" @click.stop>
        <view class="modal-header">
          <text class="modal-title">编辑第 {{ editingRow.row_number }} 行</text>
          <text class="modal-close" @click="closeEditModal">×</text>
        </view>
        <view class="modal-body">
          <view class="form-field">
            <text class="field-label">姓名 <text class="required">*</text></text>
            <input 
              class="field-input"
              v-model="editingRow.contact_name"
              placeholder="请输入姓名"
            />
          </view>
          <view class="form-field">
            <text class="field-label">收/支 <text class="required">*</text></text>
            <view class="direction-options">
              <view 
                class="direction-option income"
                :class="{ active: editingRow.direction === 1 }"
                @click="editingRow.direction = 1"
              >收入</view>
              <view 
                class="direction-option expense"
                :class="{ active: editingRow.direction === -1 }"
                @click="editingRow.direction = -1"
              >支出</view>
            </view>
          </view>
          <view class="form-field">
            <text class="field-label">金额 <text class="required">*</text></text>
            <view class="amount-input-wrapper">
              <text class="amount-prefix">¥</text>
              <input 
                class="field-input amount-input"
                type="digit"
                v-model="editingRow.amount"
                placeholder="0.00"
              />
            </view>
          </view>
          <view class="form-field">
            <text class="field-label">事件类型 <text class="required">*</text></text>
            <picker mode="selector" :range="eventTypes" @change="e => editingRow.event_type = eventTypes[e.detail.value]">
              <view class="picker-value">
                <text>{{ editingRow.event_type || '请选择' }}</text>
                <text class="picker-arrow">›</text>
              </view>
            </picker>
          </view>
          <view class="form-field">
            <text class="field-label">事件日期 <text class="required">*</text></text>
            <picker mode="date" :value="editingRow.event_date" @change="e => editingRow.event_date = e.detail.value">
              <view class="picker-value">
                <text>{{ editingRow.event_date || '请选择日期' }}</text>
                <text class="picker-arrow">›</text>
              </view>
            </picker>
          </view>
          <view class="form-field">
            <text class="field-label">备注</text>
            <input 
              class="field-input"
              v-model="editingRow.remark"
              placeholder="选填"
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
import { ref, reactive, computed } from 'vue'
import { upload, get, post, download as downloadFile } from '@/api/request'
import GButton from '@/components/GButton.vue'

// State
const step = ref('select') // select, preview
const selectedFile = ref(null)
const tempFilePath = ref('')
const defaultEventType = ref('')
const defaultEventDate = ref('')
const parsing = ref(false)
const batchId = ref(null)
const rows = ref([])
const selectedRows = ref([])
const importing = ref(false)
const filterType = ref('all')
const showEditModal = ref(false)
const editingIndex = ref(-1)
const editingRow = reactive({
  row_number: 0,
  contact_name: '',
  direction: 1,
  amount: '',
  event_type: '',
  event_date: '',
  remark: ''
})

const eventTypes = ['结婚', '满月', '生日', '乔迁', '丧事', '升学', '其他']

// Computed
const filteredRows = computed(() => {
  if (filterType.value === 'all') return rows.value
  if (filterType.value === 'valid') return rows.value.filter(r => r.is_valid)
  return rows.value.filter(r => !r.is_valid)
})

const totalCount = computed(() => rows.value.length)
const validCount = computed(() => rows.value.filter(r => r.is_valid).length)
const invalidCount = computed(() => rows.value.filter(r => !r.is_valid).length)

const isAllSelected = computed(() => {
  const validRows = rows.value.filter(r => r.is_valid)
  return validRows.length > 0 && selectedRows.value.length === validRows.length
})

const selectedValidCount = computed(() => {
  return selectedRows.value.filter(rowNum => {
    const row = rows.value.find(r => r.row_number === rowNum)
    return row && row.is_valid
  }).length
})

const importButtonText = computed(() => {
  const count = selectedValidCount.value
  if (count === 0) return '请选择要导入的记录'
  return `确认导入 ${count} 条记录`
})

// Methods
const formatFileSize = (bytes) => {
  if (!bytes) return ''
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

const chooseFile = () => {
  // #ifdef MP-WEIXIN
  uni.chooseMessageFile({
    count: 1,
    type: 'file',
    extension: ['xlsx', 'xls'],
    success: (res) => {
      const file = res.tempFiles[0]
      selectedFile.value = {
        name: file.name,
        size: file.size,
        path: file.path
      }
      tempFilePath.value = file.path
    },
    fail: () => {
      // Fallback to document picker
      uni.chooseFile({
        count: 1,
        type: 'file',
        extension: ['xlsx', 'xls'],
        success: (res) => {
          const file = res.tempFiles[0]
          selectedFile.value = {
            name: file.name,
            size: file.size,
            path: file.tempFilePath
          }
          tempFilePath.value = file.tempFilePath
        }
      })
    }
  })
  // #endif
  
  // #ifndef MP-WEIXIN
  uni.chooseFile({
    count: 1,
    type: 'file',
    extension: ['xlsx', 'xls'],
    success: (res) => {
      const file = res.tempFiles[0]
      selectedFile.value = {
        name: file.name,
        size: file.size,
        path: file.tempFilePath
      }
      tempFilePath.value = file.tempFilePath
    }
  })
  // #endif
}

const downloadTemplate = async () => {
  try {
    uni.showLoading({ title: '下载中...', mask: true })
    
    // 尝试从API下载模板
    let filePath
    try {
      filePath = await downloadFile('/import-export/excel/template', {
        showLoading: false
      })
    } catch (apiError) {
      // API下载失败，使用本地静态模板
      console.log('API下载失败，使用本地模板')
      filePath = '/static/礼金记录导入模板.xlsx'
    }
    
    uni.hideLoading()
    
    // Save to local
    // #ifdef MP-WEIXIN
    // 如果是本地文件，需要先保存到临时目录
    if (filePath.startsWith('/static/')) {
      // 显示模板格式说明
      uni.showModal({
        title: '导入模板格式',
        content: '模板包含以下列：\n• 姓名（必填）\n• 金额（必填）\n• 收/支（必填，填"收"或"支"）\n• 事件类型（必填，如结婚、满月等）\n• 日期（必填，格式：2025-01-15）\n• 备注（选填）',
        confirmText: '我知道了',
        showCancel: false
      })
      return
    }
    
    uni.openDocument({
      filePath: filePath,
      fileType: 'xlsx',
      showMenu: true,
      success: () => {
        uni.showToast({
          title: '模板已打开',
          icon: 'success'
        })
      },
      fail: () => {
        uni.showToast({
          title: '打开失败',
          icon: 'none'
        })
      }
    })
    // #endif
    
    // #ifndef MP-WEIXIN
    uni.showToast({
      title: '模板已下载',
      icon: 'success'
    })
    // #endif
  } catch (error) {
    uni.hideLoading()
    // 显示模板格式说明作为备用方案
    uni.showModal({
      title: '导入模板格式',
      content: '模板包含以下列：\n• 姓名（必填）\n• 金额（必填）\n• 收/支（必填，填"收"或"支"）\n• 事件类型（必填，如结婚、满月等）\n• 日期（必填，格式：2025-01-15）\n• 备注（选填）',
      confirmText: '我知道了',
      showCancel: false
    })
  }
}

const parseFile = async () => {
  if (!selectedFile.value || !tempFilePath.value) return
  
  parsing.value = true
  
  try {
    const formData = {}
    if (defaultEventType.value) {
      formData.default_event_type = defaultEventType.value
    }
    if (defaultEventDate.value) {
      formData.default_event_date = defaultEventDate.value
    }
    
    const result = await upload(
      '/import-export/excel/parse',
      tempFilePath.value,
      formData,
      { 
        showLoading: false,
        name: 'file'
      }
    )
    
    if (result.success || result.batch_id) {
      batchId.value = result.batch_id
      rows.value = result.rows || []
      // Select all valid rows by default
      selectedRows.value = rows.value
        .filter(r => r.is_valid)
        .map(r => r.row_number)
      step.value = 'preview'
      
      if (result.invalid_rows > 0) {
        uni.showToast({
          title: `${result.invalid_rows}行有问题，请检查`,
          icon: 'none',
          duration: 2000
        })
      }
    } else {
      throw new Error(result.message || '解析失败')
    }
  } catch (error) {
    console.error('Parse failed:', error)
    uni.showToast({
      title: error.message || '解析失败，请检查文件格式',
      icon: 'none',
      duration: 2000
    })
  } finally {
    parsing.value = false
  }
}

const isRowSelected = (rowNumber) => {
  return selectedRows.value.includes(rowNumber)
}

const toggleSelect = (rowNumber) => {
  const row = rows.value.find(r => r.row_number === rowNumber)
  if (!row || !row.is_valid) return // Only allow selecting valid rows
  
  const idx = selectedRows.value.indexOf(rowNumber)
  if (idx > -1) {
    selectedRows.value.splice(idx, 1)
  } else {
    selectedRows.value.push(rowNumber)
  }
}

const toggleSelectAll = () => {
  const validRowNumbers = rows.value
    .filter(r => r.is_valid)
    .map(r => r.row_number)
  
  if (isAllSelected.value) {
    selectedRows.value = []
  } else {
    selectedRows.value = [...validRowNumbers]
  }
}

const editRow = (index) => {
  const row = filteredRows.value[index]
  if (!row) return
  
  editingIndex.value = index
  Object.assign(editingRow, {
    row_number: row.row_number,
    contact_name: row.contact_name || '',
    direction: row.direction || 1,
    amount: row.amount?.toString() || '',
    event_type: row.event_type || '',
    event_date: row.event_date || '',
    remark: row.remark || ''
  })
  showEditModal.value = true
}

const closeEditModal = () => {
  showEditModal.value = false
  editingIndex.value = -1
}

const saveEdit = () => {
  if (editingIndex.value < 0) return
  
  const rowNumber = editingRow.row_number
  const rowIndex = rows.value.findIndex(r => r.row_number === rowNumber)
  
  if (rowIndex >= 0) {
    // Update the row
    rows.value[rowIndex] = {
      ...rows.value[rowIndex],
      contact_name: editingRow.contact_name,
      direction: editingRow.direction,
      amount: editingRow.amount,
      event_type: editingRow.event_type,
      event_date: editingRow.event_date,
      remark: editingRow.remark,
      is_valid: true, // User edited, assume valid
      errors: []
    }
    
    // Add to selected if not already
    if (!selectedRows.value.includes(rowNumber)) {
      selectedRows.value.push(rowNumber)
    }
  }
  
  closeEditModal()
}

const goBack = () => {
  step.value = 'select'
  rows.value = []
  selectedRows.value = []
  batchId.value = null
}

const confirmImport = async () => {
  if (selectedRows.value.length === 0) return
  
  // Filter to only valid selected rows
  const validSelectedRows = selectedRows.value.filter(rowNum => {
    const row = rows.value.find(r => r.row_number === rowNum)
    return row && row.is_valid
  })
  
  if (validSelectedRows.length === 0) {
    uni.showToast({
      title: '请选择有效的记录',
      icon: 'none'
    })
    return
  }
  
  importing.value = true
  
  try {
    const result = await post('/import-export/excel/confirm', {
      batch_id: batchId.value,
      selected_rows: validSelectedRows
    })
    
    if (result.success) {
      uni.showToast({
        title: `导入成功，新增 ${result.success_count} 条记录`,
        icon: 'success',
        duration: 2000
      })
      
      setTimeout(() => {
        uni.navigateBack()
      }, 1500)
    } else {
      throw new Error(result.message || '导入失败')
    }
  } catch (error) {
    console.error('Import failed:', error)
    uni.showToast({
      title: error.message || '导入失败，请重试',
      icon: 'none'
    })
  } finally {
    importing.value = false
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

// Select Section
.select-section {
  display: flex;
  flex-direction: column;
  gap: $spacing-lg;
}

.guide-card {
  @include card-style;
  @include flex-center;
  flex-direction: column;
  padding: $spacing-xl;
  text-align: center;
}

.guide-icon-emoji {
  font-size: 100rpx;
  margin-bottom: $spacing-md;
}

.guide-title {
  font-size: $font-h2;
  font-weight: $font-weight-semibold;
  color: $gray-900;
  margin-bottom: $spacing-sm;
}

.guide-desc {
  font-size: $font-body;
  color: $gray-600;
}

.file-area {
  @include card-style;
  min-height: 200rpx;
  @include flex-center;
  cursor: pointer;
  
  &:active {
    opacity: 0.9;
  }
}

.file-placeholder {
  @include flex-center;
  flex-direction: column;
  gap: $spacing-sm;
}

.placeholder-icon-emoji {
  font-size: 80rpx;
  opacity: 0.7;
}

.placeholder-text {
  font-size: $font-body;
  color: $gray-600;
}

.placeholder-hint {
  font-size: $font-caption;
  color: $gray-500;
}

.file-selected {
  display: flex;
  align-items: center;
  gap: $spacing-md;
  width: 100%;
}

.file-icon-emoji {
  font-size: 60rpx;
}

.file-info {
  flex: 1;
  min-width: 0;
}

.file-name {
  display: block;
  font-size: $font-body;
  font-weight: $font-weight-medium;
  color: $gray-900;
  @include text-ellipsis;
}

.file-size {
  display: block;
  font-size: $font-caption;
  color: $gray-500;
  margin-top: $spacing-xs;
}

.file-change {
  padding: $spacing-sm $spacing-md;
  background: $gray-050;
  border-radius: $radius-md;
  
  text {
    font-size: $font-caption;
    color: $brand-red;
  }
}

.template-section {
  @include flex-center;
  gap: $spacing-sm;
}

.template-hint {
  font-size: $font-caption;
  color: $gray-500;
}

.template-link {
  display: flex;
  align-items: center;
  gap: $spacing-xs;
  
  .link-text {
    font-size: $font-caption;
    color: $brand-red;
  }
  
  .link-icon {
    font-size: $font-caption;
    color: $brand-red;
  }
}

.settings-card {
  @include card-style;
}

.settings-title {
  font-size: $font-caption;
  color: $gray-500;
  margin-bottom: $spacing-md;
}

.setting-item {
  @include flex-between;
  padding: $spacing-md 0;
  border-bottom: 1rpx solid $gray-200;
  
  &:last-child {
    border-bottom: none;
  }
}

.setting-label {
  font-size: $font-body;
  color: $gray-700;
}

.picker-value {
  @include flex-center;
  gap: $spacing-sm;
  font-size: $font-body;
  color: $gray-900;
}

.picker-arrow {
  font-size: $font-h3;
  color: $gray-400;
}

// Preview Section
.preview-section {
  display: flex;
  flex-direction: column;
  gap: $spacing-md;
  padding-bottom: 200rpx;
}

.stats-header {
  @include card-style;
  display: flex;
  align-items: center;
}

.stat-item {
  flex: 1;
  @include flex-center;
  flex-direction: column;
  gap: $spacing-xs;
  
  &.success .stat-value {
    color: $success-green;
  }
  
  &.warning .stat-value {
    color: $warning-orange;
  }
  
  &.total .stat-value {
    color: $gray-800;
  }
}

.stat-value {
  font-size: $font-amount;
  font-weight: $font-weight-semibold;
}

.stat-label {
  font-size: $font-caption;
  color: $gray-600;
}

.stat-divider {
  width: 2rpx;
  height: 60rpx;
  background: $gray-200;
}

.filter-tabs {
  display: flex;
  gap: $spacing-sm;
  padding: $spacing-sm 0;
}

.filter-tab {
  flex: 1;
  @include flex-center;
  padding: $spacing-sm $spacing-md;
  background: $white;
  border-radius: $radius-md;
  font-size: $font-caption;
  color: $gray-600;
  transition: all $transition-fast;
  
  &.active {
    background: $brand-red;
    color: $white;
  }
  
  &.error.active {
    background: $warning-orange;
  }
}

.records-list {
  display: flex;
  flex-direction: column;
  gap: $spacing-sm;
}

.record-item {
  @include card-style;
  display: flex;
  align-items: flex-start;
  gap: $spacing-md;
  transition: all $transition-fast;
  
  &.invalid {
    border-left: 6rpx solid $error-red;
    background: rgba($error-red, 0.02);
  }
  
  &.selected {
    background: rgba($brand-red, 0.05);
  }
}

.record-checkbox {
  flex-shrink: 0;
  padding-top: $spacing-xs;
}

.checkbox {
  width: 40rpx;
  height: 40rpx;
  border: 2rpx solid $gray-300;
  border-radius: $radius-sm;
  @include flex-center;
  transition: all $transition-fast;
  
  &.checked {
    background: $brand-red;
    border-color: $brand-red;
  }
  
  &.disabled {
    background: $gray-100;
    border-color: $gray-200;
  }
}

.check-icon {
  color: $white;
  font-size: $font-caption;
}

.record-content {
  flex: 1;
  min-width: 0;
}

.record-row-num {
  font-size: $font-caption;
  color: $gray-500;
  margin-bottom: $spacing-xs;
}

.record-main {
  @include flex-between;
  margin-bottom: $spacing-xs;
}

.record-name {
  font-size: $font-h3;
  font-weight: $font-weight-medium;
  color: $gray-900;
  @include text-ellipsis;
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

.record-sub {
  @include flex-between;
  margin-bottom: $spacing-xs;
}

.record-event {
  font-size: $font-caption;
  color: $gray-600;
}

.record-date {
  font-size: $font-caption;
  color: $gray-500;
}

.record-errors {
  margin-top: $spacing-sm;
  padding: $spacing-sm;
  background: rgba($error-red, 0.05);
  border-radius: $radius-sm;
}

.error-item {
  display: flex;
  align-items: flex-start;
  gap: $spacing-xs;
  margin-bottom: $spacing-xs;
  
  &:last-child {
    margin-bottom: 0;
  }
}

.error-icon {
  font-size: $font-caption;
  color: $error-red;
}

.error-text {
  font-size: $font-caption;
  color: $error-red;
  line-height: 1.4;
}

.record-edit {
  flex-shrink: 0;
  padding: $spacing-sm;
}

.edit-icon {
  font-size: $font-h2;
  color: $gray-400;
}

.empty-state {
  @include card-style;
  @include flex-center;
  flex-direction: column;
  padding: $spacing-xxl;
  gap: $spacing-lg;
}

.empty-icon-emoji {
  font-size: 120rpx;
  opacity: 0.5;
}

.empty-text {
  font-size: $font-body;
  color: $gray-500;
  text-align: center;
}

.bottom-actions {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  background: $white;
  padding: $spacing-md $spacing-page;
  padding-bottom: calc(#{$spacing-md} + env(safe-area-inset-bottom));
  box-shadow: 0 -4rpx 20rpx rgba(0, 0, 0, 0.05);
}

.action-row {
  display: flex;
  justify-content: space-between;
  margin-bottom: $spacing-sm;
}

.action-buttons {
  display: flex;
  gap: $spacing-md;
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
  border-bottom: 1rpx solid $gray-200;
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

.required {
  color: $error-red;
}

.field-input {
  width: 100%;
  height: 80rpx;
  border: 2rpx solid $gray-200;
  border-radius: $radius-input;
  padding: 0 $spacing-md;
  font-size: $font-body;
  color: $gray-900;
  background: $white;
  
  &:focus {
    border-color: $brand-red;
  }
}

.direction-options {
  display: flex;
  gap: $spacing-sm;
}

.direction-option {
  flex: 1;
  height: 80rpx;
  @include flex-center;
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
  background: $white;
  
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

.modal-footer {
  display: flex;
  gap: $spacing-md;
  padding: $spacing-lg;
  border-top: 1rpx solid $gray-200;
  
  :deep(.g-button) {
    flex: 1;
  }
}
</style>
