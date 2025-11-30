/**
 * Contacts store - manages contacts state
 * 联系人状态管理
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { get, post, put, del } from '@/api/request'

export const useContactsStore = defineStore('contacts', () => {
  // State
  const contacts = ref([])
  const currentContact = ref(null)
  const loading = ref(false)
  const searchKeyword = ref('')
  
  // Getters
  const totalContacts = computed(() => contacts.value.length)
  
  const filteredContacts = computed(() => {
    if (!searchKeyword.value) return contacts.value
    const keyword = searchKeyword.value.toLowerCase()
    return contacts.value.filter(c => 
      c.name.toLowerCase().includes(keyword) ||
      c.relation_type?.toLowerCase().includes(keyword)
    )
  })
  
  const contactsByRelation = computed(() => {
    const grouped = {}
    contacts.value.forEach(contact => {
      const type = contact.relation_type || '其他'
      if (!grouped[type]) {
        grouped[type] = []
      }
      grouped[type].push(contact)
    })
    return grouped
  })
  
  // Actions
  const fetchContacts = async () => {
    if (loading.value) return
    
    loading.value = true
    
    try {
      const res = await get('/contacts', {}, { showLoading: false })
      contacts.value = res.items || res
      return res
    } catch (error) {
      console.error('Fetch contacts failed:', error)
      throw error
    } finally {
      loading.value = false
    }
  }
  
  const fetchContactById = async (id) => {
    try {
      const res = await get(`/contacts/${id}`)
      currentContact.value = res
      return res
    } catch (error) {
      console.error('Fetch contact failed:', error)
      throw error
    }
  }
  
  const createContact = async (data) => {
    try {
      const res = await post('/contacts', data)
      contacts.value.push(res)
      return res
    } catch (error) {
      console.error('Create contact failed:', error)
      throw error
    }
  }
  
  const updateContact = async (id, data) => {
    try {
      const res = await put(`/contacts/${id}`, data)
      const index = contacts.value.findIndex(c => c.id === id)
      if (index !== -1) {
        contacts.value[index] = res
      }
      if (currentContact.value?.id === id) {
        currentContact.value = res
      }
      return res
    } catch (error) {
      console.error('Update contact failed:', error)
      throw error
    }
  }
  
  const deleteContact = async (id) => {
    try {
      await del(`/contacts/${id}`)
      contacts.value = contacts.value.filter(c => c.id !== id)
      if (currentContact.value?.id === id) {
        currentContact.value = null
      }
    } catch (error) {
      console.error('Delete contact failed:', error)
      throw error
    }
  }
  
  const mergeContacts = async (sourceIds, targetId) => {
    try {
      const res = await post('/contacts/merge', {
        source_ids: sourceIds,
        target_id: targetId
      })
      // 刷新联系人列表
      await fetchContacts()
      return res
    } catch (error) {
      console.error('Merge contacts failed:', error)
      throw error
    }
  }
  
  const setSearchKeyword = (keyword) => {
    searchKeyword.value = keyword
  }
  
  const reset = () => {
    contacts.value = []
    currentContact.value = null
    loading.value = false
    searchKeyword.value = ''
  }
  
  return {
    // State
    contacts,
    currentContact,
    loading,
    searchKeyword,
    // Getters
    totalContacts,
    filteredContacts,
    contactsByRelation,
    // Actions
    fetchContacts,
    fetchContactById,
    createContact,
    updateContact,
    deleteContact,
    mergeContacts,
    setSearchKeyword,
    reset
  }
})
