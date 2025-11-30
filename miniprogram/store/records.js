/**
 * Records store - manages gift records state
 * 人情记录状态管理
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { get, post, put, del } from '@/api/request'

export const useRecordsStore = defineStore('records', () => {
  // State
  const records = ref([])
  const currentRecord = ref(null)
  const loading = ref(false)
  const hasMore = ref(true)
  const page = ref(1)
  const pageSize = ref(20)
  const filters = ref({
    direction: null,
    event_type: null,
    contact_name: null,
    start_date: null,
    end_date: null
  })
  
  // Getters
  const totalRecords = computed(() => records.value.length)
  
  const incomeRecords = computed(() => 
    records.value.filter(r => r.direction === 1)
  )
  
  const expenseRecords = computed(() => 
    records.value.filter(r => r.direction === -1)
  )
  
  const recentRecords = computed(() => 
    records.value.slice(0, 5)
  )
  
  // Actions
  const fetchRecords = async (reset = false) => {
    if (loading.value) return
    
    if (reset) {
      page.value = 1
      hasMore.value = true
      records.value = []
    }
    
    if (!hasMore.value) return
    
    loading.value = true
    
    try {
      const params = {
        page: page.value,
        page_size: pageSize.value,
        ...Object.fromEntries(
          Object.entries(filters.value).filter(([_, v]) => v != null)
        )
      }
      
      const res = await get('/ledger/records', params, { showLoading: false })
      
      if (reset) {
        records.value = res.items || res
      } else {
        records.value = [...records.value, ...(res.items || res)]
      }
      
      hasMore.value = (res.items || res).length >= pageSize.value
      page.value++
      
      return res
    } catch (error) {
      console.error('Fetch records failed:', error)
      throw error
    } finally {
      loading.value = false
    }
  }
  
  const fetchRecordById = async (id) => {
    try {
      const res = await get(`/ledger/records/${id}`)
      currentRecord.value = res
      return res
    } catch (error) {
      console.error('Fetch record failed:', error)
      throw error
    }
  }
  
  const createRecord = async (data) => {
    try {
      const res = await post('/ledger/records', data)
      // 添加到列表开头
      records.value.unshift(res)
      return res
    } catch (error) {
      console.error('Create record failed:', error)
      throw error
    }
  }
  
  const updateRecord = async (id, data) => {
    try {
      const res = await put(`/ledger/records/${id}`, data)
      // 更新列表中的记录
      const index = records.value.findIndex(r => r.id === id)
      if (index !== -1) {
        records.value[index] = res
      }
      if (currentRecord.value?.id === id) {
        currentRecord.value = res
      }
      return res
    } catch (error) {
      console.error('Update record failed:', error)
      throw error
    }
  }
  
  const deleteRecord = async (id) => {
    try {
      await del(`/ledger/records/${id}`)
      // 从列表中移除
      records.value = records.value.filter(r => r.id !== id)
      if (currentRecord.value?.id === id) {
        currentRecord.value = null
      }
    } catch (error) {
      console.error('Delete record failed:', error)
      throw error
    }
  }
  
  const parseText = async (text) => {
    try {
      const res = await post('/ai/parse-text', { text })
      return res
    } catch (error) {
      console.error('Parse text failed:', error)
      throw error
    }
  }
  
  const setFilters = (newFilters) => {
    filters.value = { ...filters.value, ...newFilters }
  }
  
  const clearFilters = () => {
    filters.value = {
      direction: null,
      event_type: null,
      contact_name: null,
      start_date: null,
      end_date: null
    }
  }
  
  const reset = () => {
    records.value = []
    currentRecord.value = null
    loading.value = false
    hasMore.value = true
    page.value = 1
    clearFilters()
  }
  
  return {
    // State
    records,
    currentRecord,
    loading,
    hasMore,
    page,
    filters,
    // Getters
    totalRecords,
    incomeRecords,
    expenseRecords,
    recentRecords,
    // Actions
    fetchRecords,
    fetchRecordById,
    createRecord,
    updateRecord,
    deleteRecord,
    parseText,
    setFilters,
    clearFilters,
    reset
  }
})
