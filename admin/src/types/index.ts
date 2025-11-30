// Auth types
export interface LoginParams {
  username: string
  password: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
}

export interface AdminUser {
  id: number
  username: string
  nickname: string
  role_id: number
  role_name: string
  permissions: string[]
  status: number
  last_login_at: string
  created_at: string
}

// User management types
export interface User {
  id: number
  openid: string
  nickname: string
  avatar_url: string
  mobile: string
  status: number
  created_at: string
  updated_at: string
}

export interface UserListParams {
  page: number
  page_size: number
  nickname?: string
  openid?: string
  status?: number
}

export interface UserListResponse {
  items: User[]
  total: number
  page: number
  page_size: number
}

// Role types
export interface Role {
  id: number
  name: string
  description: string
  permissions: string[]
  created_at: string
}

// Stats types
export interface DashboardStats {
  dau: number
  mau: number
  new_users_today: number
  new_users_week: number
  retention_rate: number
  total_records: number
  total_amount: number
}

export interface TrendData {
  date: string
  value: number
}

// Config types
export interface SystemConfig {
  id: number
  config_key: string
  config_value: string
  description: string
  updated_at: string
}
