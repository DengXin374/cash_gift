import { get, post, put } from './request'

export interface SystemConfig {
  id: number
  config_key: string
  config_value: string
  description: string
  updated_by?: number
  updated_at: string
}

export interface ConfigListResponse {
  items: SystemConfig[]
  total: number
}

// Get config list
export const getConfigList = (): Promise<ConfigListResponse> => {
  return get('/config')
}

// Get config by key
export const getConfigByKey = (key: string): Promise<SystemConfig> => {
  return get(`/config/${key}`)
}

// Update config
export const updateConfig = (key: string, value: string): Promise<SystemConfig> => {
  return put(`/config/${key}`, { config_value: value })
}

// Batch update configs
export const batchUpdateConfig = (configs: Record<string, string>): Promise<void> => {
  return post('/config/batch', { configs })
}
