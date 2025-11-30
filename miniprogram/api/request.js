/**
 * API Request wrapper for uni-app
 * 礼数有数 - 请求封装
 */

// 从环境变量或配置获取基础URL
const BASE_URL = import.meta.env?.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'

// 请求队列（用于token刷新时暂存请求）
let isRefreshing = false
let requestQueue = []

/**
 * 获取存储的Token
 */
const getToken = () => {
  return uni.getStorageSync('access_token')
}

/**
 * 获取刷新Token
 */
const getRefreshToken = () => {
  return uni.getStorageSync('refresh_token')
}

/**
 * 保存Token
 */
const saveTokens = (accessToken, refreshToken) => {
  uni.setStorageSync('access_token', accessToken)
  if (refreshToken) {
    uni.setStorageSync('refresh_token', refreshToken)
  }
}

/**
 * 清除Token
 */
const clearTokens = () => {
  uni.removeStorageSync('access_token')
  uni.removeStorageSync('refresh_token')
  uni.removeStorageSync('user_info')
}

/**
 * 刷新Token
 */
const refreshAccessToken = async () => {
  const refreshToken = getRefreshToken()
  if (!refreshToken) {
    return null
  }
  
  try {
    const response = await new Promise((resolve, reject) => {
      uni.request({
        url: `${BASE_URL}/auth/refresh`,
        method: 'POST',
        data: { refresh_token: refreshToken },
        header: { 'Content-Type': 'application/json' },
        success: resolve,
        fail: reject
      })
    })
    
    if (response.statusCode === 200 && response.data?.access_token) {
      saveTokens(response.data.access_token, response.data.refresh_token)
      return response.data.access_token
    }
    return null
  } catch (error) {
    console.error('Token refresh failed:', error)
    return null
  }
}

/**
 * 请求拦截器
 */
const requestInterceptor = (config) => {
  const token = getToken()
  if (token) {
    config.header = {
      ...config.header,
      'Authorization': `Bearer ${token}`
    }
  }
  
  // 添加请求时间戳（防止缓存）
  if (config.method === 'GET') {
    config.data = {
      ...config.data,
      _t: Date.now()
    }
  }
  
  return config
}

/**
 * 响应拦截器
 */
const responseInterceptor = async (response, originalConfig) => {
  const { statusCode, data } = response
  
  // 成功响应
  if (statusCode >= 200 && statusCode < 300) {
    return data
  }
  
  // 401 未授权 - 尝试刷新Token
  if (statusCode === 401) {
    if (!isRefreshing) {
      isRefreshing = true
      
      const newToken = await refreshAccessToken()
      
      if (newToken) {
        isRefreshing = false
        // 重试队列中的请求
        requestQueue.forEach(cb => cb(newToken))
        requestQueue = []
        
        // 重试当前请求
        originalConfig.header['Authorization'] = `Bearer ${newToken}`
        return request(originalConfig)
      } else {
        // 刷新失败，跳转登录
        isRefreshing = false
        requestQueue = []
        clearTokens()
        
        uni.showToast({
          title: '登录已过期，请重新登录',
          icon: 'none',
          duration: 2000
        })
        
        setTimeout(() => {
          uni.reLaunch({ url: '/pages/login/index' })
        }, 1500)
        
        return Promise.reject(new Error('Unauthorized'))
      }
    } else {
      // 正在刷新Token，将请求加入队列
      return new Promise((resolve) => {
        requestQueue.push((token) => {
          originalConfig.header['Authorization'] = `Bearer ${token}`
          resolve(request(originalConfig))
        })
      })
    }
  }
  
  // 403 禁止访问
  if (statusCode === 403) {
    uni.showToast({
      title: '没有权限访问',
      icon: 'none'
    })
    return Promise.reject(new Error('Forbidden'))
  }
  
  // 404 未找到
  if (statusCode === 404) {
    return Promise.reject(new Error('Resource not found'))
  }
  
  // 422 验证错误
  if (statusCode === 422) {
    const errorMsg = data?.detail?.[0]?.msg || data?.message || '数据验证失败'
    uni.showToast({
      title: errorMsg,
      icon: 'none'
    })
    return Promise.reject(new Error(errorMsg))
  }
  
  // 500 服务器错误
  if (statusCode >= 500) {
    uni.showToast({
      title: '服务器繁忙，请稍后重试',
      icon: 'none'
    })
    return Promise.reject(new Error('Server error'))
  }
  
  // 其他错误
  const errorMsg = data?.message || data?.detail || '请求失败'
  uni.showToast({
    title: errorMsg,
    icon: 'none'
  })
  return Promise.reject(new Error(errorMsg))
}

/**
 * 发起HTTP请求
 * @param {Object} options - 请求配置
 * @returns {Promise}
 */
export const request = (options) => {
  const config = requestInterceptor({
    url: options.url.startsWith('http') ? options.url : `${BASE_URL}${options.url}`,
    method: options.method || 'GET',
    data: options.data,
    header: {
      'Content-Type': 'application/json',
      ...options.header
    },
    timeout: options.timeout || 30000
  })
  
  // 显示加载提示
  if (options.showLoading !== false) {
    uni.showLoading({
      title: options.loadingText || '加载中...',
      mask: true
    })
  }
  
  return new Promise((resolve, reject) => {
    uni.request({
      ...config,
      success: async (res) => {
        if (options.showLoading !== false) {
          uni.hideLoading()
        }
        try {
          const result = await responseInterceptor(res, options)
          resolve(result)
        } catch (error) {
          reject(error)
        }
      },
      fail: (err) => {
        if (options.showLoading !== false) {
          uni.hideLoading()
        }
        
        // 网络错误
        if (err.errMsg?.includes('timeout')) {
          uni.showToast({
            title: '请求超时，请检查网络',
            icon: 'none'
          })
        } else {
          uni.showToast({
            title: '网络请求失败',
            icon: 'none'
          })
        }
        reject(err)
      }
    })
  })
}

/**
 * GET请求
 */
export const get = (url, data, options = {}) => 
  request({ url, method: 'GET', data, ...options })

/**
 * POST请求
 */
export const post = (url, data, options = {}) => 
  request({ url, method: 'POST', data, ...options })

/**
 * PUT请求
 */
export const put = (url, data, options = {}) => 
  request({ url, method: 'PUT', data, ...options })

/**
 * DELETE请求
 */
export const del = (url, data, options = {}) => 
  request({ url, method: 'DELETE', data, ...options })

/**
 * PATCH请求
 */
export const patch = (url, data, options = {}) => 
  request({ url, method: 'PATCH', data, ...options })

/**
 * 上传文件
 * @param {string} url - 上传地址
 * @param {string} filePath - 文件路径
 * @param {Object} formData - 额外表单数据
 * @param {Object} options - 其他配置
 */
export const upload = (url, filePath, formData = {}, options = {}) => {
  const token = getToken()
  
  if (options.showLoading !== false) {
    uni.showLoading({
      title: '上传中...',
      mask: true
    })
  }
  
  return new Promise((resolve, reject) => {
    const uploadTask = uni.uploadFile({
      url: url.startsWith('http') ? url : `${BASE_URL}${url}`,
      filePath,
      name: options.name || 'file',
      formData,
      header: {
        'Authorization': token ? `Bearer ${token}` : ''
      },
      success: (res) => {
        if (options.showLoading !== false) {
          uni.hideLoading()
        }
        
        if (res.statusCode === 200) {
          try {
            const data = JSON.parse(res.data)
            resolve(data)
          } catch (e) {
            resolve(res.data)
          }
        } else {
          uni.showToast({
            title: '上传失败',
            icon: 'none'
          })
          reject(new Error('Upload failed'))
        }
      },
      fail: (err) => {
        if (options.showLoading !== false) {
          uni.hideLoading()
        }
        uni.showToast({
          title: '上传失败',
          icon: 'none'
        })
        reject(err)
      }
    })
    
    // 上传进度回调
    if (options.onProgress) {
      uploadTask.onProgressUpdate((res) => {
        options.onProgress(res.progress, res.totalBytesSent, res.totalBytesExpectedToSend)
      })
    }
  })
}

/**
 * 下载文件
 * @param {string} url - 下载地址
 * @param {Object} options - 配置
 */
export const download = (url, options = {}) => {
  const token = getToken()
  
  if (options.showLoading !== false) {
    uni.showLoading({
      title: '下载中...',
      mask: true
    })
  }
  
  return new Promise((resolve, reject) => {
    const downloadTask = uni.downloadFile({
      url: url.startsWith('http') ? url : `${BASE_URL}${url}`,
      header: {
        'Authorization': token ? `Bearer ${token}` : ''
      },
      success: (res) => {
        if (options.showLoading !== false) {
          uni.hideLoading()
        }
        
        if (res.statusCode === 200) {
          resolve(res.tempFilePath)
        } else {
          uni.showToast({
            title: '下载失败',
            icon: 'none'
          })
          reject(new Error('Download failed'))
        }
      },
      fail: (err) => {
        if (options.showLoading !== false) {
          uni.hideLoading()
        }
        uni.showToast({
          title: '下载失败',
          icon: 'none'
        })
        reject(err)
      }
    })
    
    // 下载进度回调
    if (options.onProgress) {
      downloadTask.onProgressUpdate((res) => {
        options.onProgress(res.progress, res.totalBytesWritten, res.totalBytesExpectedToWrite)
      })
    }
  })
}

export default {
  request,
  get,
  post,
  put,
  del,
  patch,
  upload,
  download,
  getToken,
  saveTokens,
  clearTokens
}
