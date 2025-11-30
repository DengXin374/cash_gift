import { get } from './request'

export interface DashboardStats {
  dau: number
  mau: number
  new_users_today: number
  new_users_month: number
  retention_rate: number
  total_users: number
  active_users: number
  total_records: number
}

export interface UserTrend {
  date: string
  new_users: number
  active_users: number
}

export interface FeatureUsage {
  feature: string
  usage_count: number
  user_count: number
}

// Get dashboard statistics
export const getDashboardStats = (): Promise<DashboardStats> => {
  return get('/stats/dashboard')
}

// Get user trend data
export const getUserTrend = (days: number = 30): Promise<UserTrend[]> => {
  return get('/stats/user-trend', { days })
}

// Get feature usage statistics
export const getFeatureUsage = (): Promise<FeatureUsage[]> => {
  return get('/stats/feature-usage')
}

// Export report
export const exportReport = (type: string, params?: any): Promise<{ download_url: string }> => {
  return get('/stats/export', { type, ...params })
}
