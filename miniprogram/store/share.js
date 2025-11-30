/**
 * Share store - manages family sharing state
 * 家庭共享状态管理
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { get, post, del } from '@/api/request'

export const useShareStore = defineStore('share', () => {
  // State
  const shareRelations = ref([])
  const currentSharerData = ref(null)
  const inviteCode = ref('')
  const inviteExpires = ref(null)
  const loading = ref(false)
  const viewingSharerIndex = ref(-1) // -1 表示查看自己的数据
  
  // Getters
  const hasShareRelations = computed(() => shareRelations.value.length > 0)
  
  const myShares = computed(() => 
    shareRelations.value.filter(r => r.is_owner)
  )
  
  const sharedWithMe = computed(() => 
    shareRelations.value.filter(r => !r.is_owner)
  )
  
  const currentSharer = computed(() => {
    if (viewingSharerIndex.value < 0) return null
    return sharedWithMe.value[viewingSharerIndex.value] || null
  })
  
  const isViewingSharedData = computed(() => viewingSharerIndex.value >= 0)
  
  // Actions
  const fetchShareRelations = async () => {
    loading.value = true
    
    try {
      const res = await get('/share/relations', {}, { showLoading: false })
      shareRelations.value = res.items || res
      return res
    } catch (error) {
      console.error('Fetch share relations failed:', error)
      throw error
    } finally {
      loading.value = false
    }
  }
  
  const generateInviteCode = async () => {
    try {
      const res = await post('/share/invite')
      inviteCode.value = res.invite_code
      inviteExpires.value = res.expires_at
      return res
    } catch (error) {
      console.error('Generate invite code failed:', error)
      throw error
    }
  }
  
  const acceptInvite = async (code) => {
    try {
      const res = await post('/share/accept', { invite_code: code })
      // 刷新共享关系列表
      await fetchShareRelations()
      return res
    } catch (error) {
      console.error('Accept invite failed:', error)
      throw error
    }
  }
  
  const revokeShare = async (relationId) => {
    try {
      await del(`/share/relations/${relationId}`)
      shareRelations.value = shareRelations.value.filter(r => r.id !== relationId)
      
      // 如果正在查看被撤销的共享数据，切换回自己的数据
      if (currentSharer.value?.id === relationId) {
        viewingSharerIndex.value = -1
        currentSharerData.value = null
      }
    } catch (error) {
      console.error('Revoke share failed:', error)
      throw error
    }
  }
  
  const fetchSharedRecords = async (sharerId, params = {}) => {
    try {
      const res = await get(`/share/shared-data/${sharerId}/records`, params)
      currentSharerData.value = res
      return res
    } catch (error) {
      console.error('Fetch shared records failed:', error)
      throw error
    }
  }
  
  const switchToSharer = (index) => {
    viewingSharerIndex.value = index
    if (index >= 0 && sharedWithMe.value[index]) {
      fetchSharedRecords(sharedWithMe.value[index].sharer_id)
    } else {
      currentSharerData.value = null
    }
  }
  
  const switchToMyData = () => {
    viewingSharerIndex.value = -1
    currentSharerData.value = null
  }
  
  const reset = () => {
    shareRelations.value = []
    currentSharerData.value = null
    inviteCode.value = ''
    inviteExpires.value = null
    loading.value = false
    viewingSharerIndex.value = -1
  }
  
  return {
    // State
    shareRelations,
    relations: shareRelations, // Alias for compatibility
    currentSharerData,
    inviteCode,
    inviteExpires,
    loading,
    viewingSharerIndex,
    // Getters
    hasShareRelations,
    myShares,
    sharedWithMe,
    currentSharer,
    isViewingSharedData,
    // Actions
    fetchShareRelations,
    generateInviteCode,
    acceptInvite,
    revokeShare,
    fetchSharedRecords,
    switchToSharer,
    switchToMyData,
    reset
  }
})
