import { post, get } from './request'
import type { LoginParams, LoginResponse, AdminUser } from '@/types'

export const login = (params: LoginParams): Promise<LoginResponse> => {
  return post('/auth/login', params)
}

export const logout = (): Promise<void> => {
  return post('/auth/logout')
}

export const getUserInfo = (): Promise<AdminUser> => {
  return get('/auth/me')
}
