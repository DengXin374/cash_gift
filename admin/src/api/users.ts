import { get, put, del } from './request'

export interface User {
  id: number
  openid: string
  nickname: string
  avatar_url: string
  mobile?: string
  status: number
  created_at: string
  updated_at: string
}

export interface UserListParams {
  page?: number
  page_size?: number
  keyword?: string
  status?: number
  start_date?: string
  end_date?: string
}

export interface UserListResponse {
  items: User[]
  total: number
  page: number
  page_size: number
}

// Get user list
export const getUserList = (params: UserListParams): Promise<UserListResponse> => {
  return get('/users', params)
}

// Get user detail
export const getUserDetail = (id: number): Promise<User> => {
  return get(`/users/${id}`)
}

// Update user status
export const updateUserStatus = (id: number, status: number): Promise<void> => {
  return put(`/users/${id}/status`, { status })
}

// Delete user
export const deleteUser = (id: number): Promise<void> => {
  return del(`/users/${id}`)
}
