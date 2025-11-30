import { get, post, put, del } from './request'

export interface Role {
  id: number
  name: string
  description: string
  permissions: string[]
  created_at: string
}

export interface RoleListResponse {
  items: Role[]
  total: number
}

// Get role list
export const getRoleList = (): Promise<RoleListResponse> => {
  return get('/roles')
}

// Get role detail
export const getRoleDetail = (id: number): Promise<Role> => {
  return get(`/roles/${id}`)
}

// Create role
export const createRole = (data: Partial<Role>): Promise<Role> => {
  return post('/roles', data)
}

// Update role
export const updateRole = (id: number, data: Partial<Role>): Promise<Role> => {
  return put(`/roles/${id}`, data)
}

// Delete role
export const deleteRole = (id: number): Promise<void> => {
  return del(`/roles/${id}`)
}
