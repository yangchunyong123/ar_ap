import axios from 'axios'
import { message } from 'ant-design-vue'

// 请求重试配置
const MAX_RETRY_COUNT = 3
const RETRY_DELAY = 1000

// 调试API配置
const apiBaseURL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api';

// 创建axios实例
const api = axios.create({
  baseURL: apiBaseURL,
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json'
  },
  // 添加重试配置
  retry: MAX_RETRY_COUNT,
  retryDelay: RETRY_DELAY
})

// Token刷新状态管理
let isRefreshing = false
let failedQueue = []

/**
 * 处理失败队列
 * @param {Error} error - 错误对象
 * @param {string} token - 新的访问令牌
 */
const processQueue = (error, token = null) => {
  failedQueue.forEach(({ resolve, reject }) => {
    if (error) {
      reject(error)
    } else {
      resolve(token)
    }
  })

  failedQueue = []
}

/**
 * 刷新访问令牌
 * @returns {Promise<string>} 新的访问令牌
 */
const refreshAccessToken = async () => {
  const refreshToken = localStorage.getItem('refresh_token')
  if (!refreshToken) {
    throw new Error('No refresh token available')
  }

  try {
    const response = await axios.post(
      `${import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'}/api/auth/refresh-token/`,
      { refresh: refreshToken }
    )

    const { access_token } = response.data.data
    localStorage.setItem('access_token', access_token)
    return access_token
  } catch (error) {
    // 刷新失败，清除所有token
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    localStorage.removeItem('user')
    throw error
  }
}

/**
 * 请求重试函数
 * @param {Object} config - axios配置对象
 * @returns {Promise} 重试的请�? */
const retryRequest = (config) => {
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve(api(config))
    }, config.retryDelay || RETRY_DELAY)
  })
}

// 请求拦截器
api.interceptors.request.use(
config => {
  // 添加访问令牌
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }

  // 添加CSRF令牌（如果存在）
  const csrfToken = document.querySelector('meta[name="csrf-token"]')?.getAttribute('content')
  if (csrfToken) {
    config.headers['X-CSRFToken'] = csrfToken
  }

  // 添加请求时间戳用于调试
  config.metadata = { startTime: new Date() }

  return config
},
  error => {
        return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
response => {
  // 记录请求耗时
  if (response.config.metadata) {
    const endTime = new Date()
    const duration = endTime - response.config.metadata.startTime

  }

  return response.data
},
  async error => {
    const originalRequest = error.config



    // 处理401未授权错误（token过期）
    if (error.response?.status === 401 && !originalRequest._retry) {
    if (isRefreshing) {
      // 如果正在刷新token，将请求加入队列
      return new Promise((resolve, reject) => {
        failedQueue.push({ resolve, reject })
      }).then(token => {
        originalRequest.headers.Authorization = `Bearer ${token}`
        return api(originalRequest)
      }).catch(err => {
        return Promise.reject(err)
      })
    }

    originalRequest._retry = true
    isRefreshing = true

    try {
      const newToken = await refreshAccessToken()
      processQueue(null, newToken)
      originalRequest.headers.Authorization = `Bearer ${newToken}`
      return api(originalRequest)
    } catch (refreshError) {
      processQueue(refreshError, null)

      // 刷新失败，跳转到登录页
      if (window.location.pathname !== '/login') {
        message.error('登录已过期，请重新登录')
        window.location.href = '/login'
      }
    return Promise.reject(refreshError)
  } finally {
    isRefreshing = false
  }
}

// 处理网络错误和超时，实现请求重试
if (
  (error.code === 'ECONNABORTED' || error.code === 'NETWORK_ERROR' || !error.response) &&
  originalRequest &&
  originalRequest.retry > 0
) {
  originalRequest.retry -= 1

  return retryRequest(originalRequest)
}

// 处理其他HTTP错误
if (error.response) {
  const { status, data } = error.response

  switch (status) {
    case 403:
      message.error('权限不足，无法访问该资源')
      break
    case 404:
      message.error('请求的资源不存在')
      break
    case 400:
      // Bad Request - 通常是请求参数错误
      if (data?.error) {
        message.error(data.error)
      } else if (data?.message) {
        message.error(data.message)
      } else if (data?.detail) {
        message.error(data.detail)
      } else {
        message.error('请求参数错误，请检查输入的数据')
      }
      break
        case 422:
  // 表单验证错误
  if (data?.errors) {
    const errorMessages = Object.values(data.errors).flat()
    message.error(errorMessages.join(', '))
  } else {
    message.error(data?.message || '请求参数错误')
  }
  break
        case 429:
  message.error('请求过于频繁，请稍后再试')
  break
        case 500:
        case 502:
        case 503:
        case 504:
          message.error('服务器错误，请稍后重试')
          break
        default:
          if (data?.message) {
            message.error(data.message)
          } else {
            message.error(`请求失败 (${status})`)
          }
          break
      }
    } else if (error.code === 'ECONNABORTED') {
      message.error('请求超时，请检查网络连接')
    } else if (error.code === 'NETWORK_ERROR') {
      message.error('网络连接失败，请检查网络设置')
    } else {
      message.error('请求失败，请稍后重试')
    }

    return Promise.reject(error)
  }
)

export default api
