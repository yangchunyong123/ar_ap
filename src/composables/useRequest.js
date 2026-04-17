import { ref, reactive } from 'vue'
import { message } from 'ant-design-vue'

/**
 * 请求状态管理组合式函数
 * 提供统一的加载状态、错误处理和数据管理
 */
export function useRequest() {
  // 加载状态
  const loading = ref(false)
  const submitting = ref(false)

  // 错误状态
  const error = ref(null)
  const errors = reactive({})

  // 数据状态
  const data = ref(null)

  /**
   * 执行异步请求
   * @param {Function} requestFn - 请求函数
   * @param {Object} options - 配置选项
   * @param {boolean} options.showLoading - 是否显示加载状态
   * @param {boolean} options.showError - 是否显示错误消息
   * @param {boolean} options.showSuccess - 是否显示成功消息
   * @param {string} options.successMessage - 成功消息
   * @param {string} options.loadingMessage - 加载消息
   * @param {boolean} options.resetError - 是否重置错误状态
   * @returns {Promise} 请求结果
   */
  const execute = async (requestFn, options = {}) => {
    const {
      showLoading = true,
      showError = true,
      showSuccess = false,
      successMessage = '操作成功',
      loadingMessage = '处理中...',
      resetError = true
    } = options

    try {
      // 重置状态
      if (resetError) {
        error.value = null
        clearErrors()
      }

      // 设置加载状态
      if (showLoading) {
        loading.value = true
        if (loadingMessage) {
          message.loading(loadingMessage)
        }
      }

      // 执行请求
      const result = await requestFn()

      // 保存数据
      data.value = result

      // 显示成功消息
      if (showSuccess && successMessage) {
        message.success(successMessage)
      }

      return result

    } catch (err) {


      // 处理错误
      handleError(err, showError)

      // 重新抛出错误，让调用者可以进一步处理
      throw err

    } finally {
      // 清除加载状态
      if (showLoading) {
        loading.value = false
        message.destroy()
      }
    }
  }

  /**
   * 执行提交请求（如表单提交）
   * @param {Function} requestFn - 请求函数
   * @param {Object} options - 配置选项
   * @returns {Promise} 请求结果
   */
  const submit = async (requestFn, options = {}) => {
    const defaultOptions = {
      showLoading: true,
      showError: true,
      showSuccess: true,
      successMessage: '提交成功',
      loadingMessage: '提交中...',
      ...options
    }

    try {
      submitting.value = true
      return await execute(requestFn, defaultOptions)
    } finally {
      submitting.value = false
    }
  }

  /**
   * 处理错误
   * @param {Error} err - 错误对象
   * @param {boolean} showError - 是否显示错误消息
   */
  const handleError = (err, showError = true) => {
    error.value = err

    // 处理不同类型的错误
    if (err.response) {
      const { status, data } = err.response

      switch (status) {
        case 400:
          // 表单验证错误
          if (data && typeof data === 'object') {
            handleValidationErrors(data)
          }
          if (showError) {
            message.error(data.message || data.detail || '请求参数错误')
          }
          break

        case 401:
          // 未授权
          if (showError) {
            message.error('登录已过期，请重新登录')
          }
          // 可以在这里触发登出逻辑
          break

        case 403:
          // 权限不足
          if (showError) {
            message.error('权限不足，无法执行此操作')
          }
          break

        case 404:
          // 资源不存在
          if (showError) {
            message.error('请求的资源不存在')
          }
          break

        case 422:
          // 数据验证错误
          if (data && typeof data === 'object') {
            handleValidationErrors(data)
          }
          if (showError) {
            message.error(data.message || '数据验证失败')
          }
          break

        case 429:
          // 请求过于频繁
          if (showError) {
            message.error('请求过于频繁，请稍后再试')
          }
          break

        case 500:
          // 服务器错误
          if (showError) {
            message.error('服务器内部错误，请稍后重试')
          }
          break

        default:
          if (showError) {
            message.error(data.message || data.detail || `请求失败 (${status})`)
          }
      }
    } else if (err.request) {
      // 网络错误
      if (showError) {
        message.error('网络连接失败，请检查网络设置')
      }
    } else {
      // 其他错误
      if (showError) {
        message.error(err.message || '未知错误')
      }
    }
  }

  /**
   * 处理表单验证错误
   * @param {Object} errorData - 错误数据
   */
  const handleValidationErrors = (errorData) => {
    // 清空之前的错误
    clearErrors()

    // 设置新的错误
    if (errorData.errors) {
      Object.assign(errors, errorData.errors)
    } else if (typeof errorData === 'object') {
      // 直接是字段错误对象
      Object.keys(errorData).forEach(field => {
        if (Array.isArray(errorData[field])) {
          errors[field] = errorData[field][0] // 取第一个错误消息
        } else {
          errors[field] = errorData[field]
        }
      })
    }
  }

  /**
   * 清除所有错误
   */
  const clearErrors = () => {
    Object.keys(errors).forEach(key => {
      delete errors[key]
    })
  }

  /**
   * 清除特定字段的错误
   * @param {string} field - 字段名
   */
  const clearError = (field) => {
    delete errors[field]
  }

  /**
   * 获取字段错误消息
   * @param {string} field - 字段名
   * @returns {string|undefined} 错误消息
   */
  const getError = (field) => {
    return errors[field]
  }

  /**
   * 检查字段是否有错误
   * @param {string} field - 字段名
   * @returns {boolean} 是否有错误
   */
  const hasError = (field) => {
    return !!errors[field]
  }

  /**
   * 重置所有状态
   */
  const reset = () => {
    loading.value = false
    submitting.value = false
    error.value = null
    data.value = null
    clearErrors()
  }

  return {
    // 状态
    loading,
    submitting,
    error,
    errors,
    data,

    // 方法
    execute,
    submit,
    handleError,
    clearErrors,
    clearError,
    getError,
    hasError,
    reset
  }
}

/**
 * 全局错误处理组合式函数
 * 用于处理全局级别的错误
 */
export function useGlobalError() {
  const globalError = ref(null)
  const globalLoading = ref(false)

  /**
   * 设置全局错误
   * @param {Error} error - 错误对象
   */
  const setGlobalError = (error) => {
    globalError.value = error

  }

  /**
   * 清除全局错误
   */
  const clearGlobalError = () => {
    globalError.value = null
  }

  /**
   * 设置全局加载状态
   * @param {boolean} loading - 加载状态
   */
  const setGlobalLoading = (loading) => {
    globalLoading.value = loading
  }

  return {
    globalError,
    globalLoading,
    setGlobalError,
    clearGlobalError,
    setGlobalLoading
  }
}