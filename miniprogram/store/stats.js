/**
 * Stats store - manages statistics state
 * 统计数据状态管理
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { get } from '@/api/request'

export const useStatsStore = defineStore('stats', () => {
  // State
  const summary = ref({
    total_income: 0,
    total_expense: 0,
    net_balance: 0,
    record_count: 0
  })
  const monthlyTrend = ref([])
  const eventDistribution = ref([])
  const topContacts = ref([])
  const loading = ref(false)
  const period = ref('year') // year, month, all
  
  // Getters
  const netBalance = computed(() => summary.value.net_balance)
  
  const totalIncome = computed(() => summary.value.total_income)
  
  const totalExpense = computed(() => summary.value.total_expense)
  
  const recordCount = computed(() => summary.value.record_count)
  
  const isPositiveBalance = computed(() => summary.value.net_balance >= 0)
  
  // Helper function to convert period to date range
  const getPeriodDateRange = (periodType) => {
    const now = new Date()
    const params = {}
    
    // 格式化日期为 YYYY-MM-DD（本地时间）
    const formatDate = (date) => {
      const year = date.getFullYear()
      const month = String(date.getMonth() + 1).padStart(2, '0')
      const day = String(date.getDate()).padStart(2, '0')
      return `${year}-${month}-${day}`
    }
    
    if (periodType === 'year') {
      // 本年：从今年1月1日到今天
      const startDate = new Date(now.getFullYear(), 0, 1)
      params.start_date = formatDate(startDate)
      params.end_date = formatDate(now)
    } else if (periodType === 'month') {
      // 本月：从本月1日到今天
      const startDate = new Date(now.getFullYear(), now.getMonth(), 1)
      params.start_date = formatDate(startDate)
      params.end_date = formatDate(now)
    }
    // 'all' 不传日期参数，返回所有数据
    
    return params
  }
  
  // Actions
  const fetchSummary = async (periodType = 'year') => {
    try {
      const params = getPeriodDateRange(periodType)
      const res = await get('/stats/summary', params, { showLoading: false })
      summary.value = res
      period.value = periodType
      return res
    } catch (error) {
      console.error('Fetch summary failed:', error)
      throw error
    }
  }
  
  const fetchMonthlyTrend = async (year = new Date().getFullYear()) => {
    try {
      const res = await get('/stats/monthly-trend', { year }, { showLoading: false })
      // 后端返回 { trends: [...] }，提取 trends 数组
      monthlyTrend.value = res.trends || res || []
      return monthlyTrend.value
    } catch (error) {
      console.error('Fetch monthly trend failed:', error)
      throw error
    }
  }
  
  const fetchEventDistribution = async (periodType = 'year') => {
    try {
      const params = getPeriodDateRange(periodType)
      const res = await get('/stats/event-distribution', params, { showLoading: false })
      // 后端返回 { distribution: [...] }，提取 distribution 数组
      eventDistribution.value = res.distribution || res || []
      return eventDistribution.value
    } catch (error) {
      console.error('Fetch event distribution failed:', error)
      throw error
    }
  }
  
  const fetchTopContacts = async (limit = 10, periodType = 'year') => {
    try {
      const params = { limit, ...getPeriodDateRange(periodType) }
      const res = await get('/stats/top-contacts', params, { showLoading: false })
      // 后端返回 { contacts: [...] }，提取 contacts 数组
      topContacts.value = res.contacts || res || []
      return topContacts.value
    } catch (error) {
      console.error('Fetch top contacts failed:', error)
      throw error
    }
  }
  
  const fetchAllStats = async (periodType = 'year') => {
    loading.value = true
    
    try {
      await Promise.all([
        fetchSummary(periodType),
        fetchMonthlyTrend(),
        fetchEventDistribution(periodType),
        fetchTopContacts(10, periodType)
      ])
    } catch (error) {
      console.error('Fetch all stats failed:', error)
      throw error
    } finally {
      loading.value = false
    }
  }
  
  const setPeriod = (newPeriod) => {
    period.value = newPeriod
  }
  
  const reset = () => {
    summary.value = {
      total_income: 0,
      total_expense: 0,
      net_balance: 0,
      record_count: 0
    }
    monthlyTrend.value = []
    eventDistribution.value = []
    topContacts.value = []
    loading.value = false
    period.value = 'year'
  }
  
  return {
    // State
    summary,
    monthlyTrend,
    eventDistribution,
    topContacts,
    loading,
    period,
    // Getters
    netBalance,
    totalIncome,
    totalExpense,
    recordCount,
    isPositiveBalance,
    // Actions
    fetchSummary,
    fetchMonthlyTrend,
    fetchEventDistribution,
    fetchTopContacts,
    fetchAllStats,
    setPeriod,
    reset
  }
})
