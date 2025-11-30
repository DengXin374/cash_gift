/**
 * Store index - exports all stores
 * 礼数有数 - 状态管理
 */
import { createPinia } from 'pinia'

// 创建 Pinia 实例
const pinia = createPinia()

// 导出所有 stores
export { useUserStore } from './user'
export { useRecordsStore } from './records'
export { useContactsStore } from './contacts'
export { useStatsStore } from './stats'
export { useShareStore } from './share'

export default pinia
