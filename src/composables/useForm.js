import { ref, reactive, computed } from 'vue'
import { useRequest } from './useRequest'

/**
 * 表单处理组合式函数
 * 提供表单验证、提交、重置等功能
 */
export function useForm(initialData = {}, validationRules = {}) {
  // 表单数据
  const formData = reactive({ ...initialData })

  // 验证状态
  const validating = ref(false)
  const touched = reactive({})
  const errors = reactive({})

  // 使用请求管理
  const { submit, loading, error: requestError } = useRequest()

  /**
   * 验证单个字段
   * @param {string} field - 字段名
   * @param {any} value - 字段值
   * @returns {string|null} 错误消息
   */
  const validateField = async (field, value) => {
    const rules = validationRules[field]
    if (!rules || !Array.isArray(rules)) {
      return null
    }

    for (const rule of rules) {
      try {
        // 必填验证
        if (rule.required && (!value || (typeof value === 'string' && !value.trim()))) {
          return rule.message || `${field}是必填项`
        }

        // 跳过空值的其他验证（除非是必填）
        if (!value && !rule.required) {
          continue
        }

        // 类型验证
        if (rule.type) {
          const isValid = await validateType(value, rule.type)
          if (!isValid) {
            return rule.message || `${field}格式不正确`
          }
        }

        // 长度验证
        if (rule.min !== undefined && value.length < rule.min) {
          return rule.message || `${field}长度不能少于${rule.min}位`
        }

        if (rule.max !== undefined && value.length > rule.max) {
          return rule.message || `${field}长度不能超过${rule.max}位`
        }

        // 正则验证
        if (rule.pattern && !rule.pattern.test(value)) {
          return rule.message || `${field}格式不正确`
        }

        // 自定义验证器
        if (rule.validator && typeof rule.validator === 'function') {
          const result = await rule.validator(value, formData)
          if (result !== true) {
            return result || rule.message || `${field}验证失败`
          }
        }

      } catch (error) {

        return rule.message || `${field}验证失败`
      }
    }

    return null
  }

  /**
   * 验证数据类型
   * @param {any} value - 值
   * @param {string} type - 类型
   * @returns {boolean} 是否有效
   */
  const validateType = async (value, type) => {
    switch (type) {
      case 'email':
        return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)
      case 'phone':
        return /^1[3-9]\d{9}$/.test(value)
      case 'url':
        try {
          new URL(value)
          return true
        } catch {
          return false
        }
      case 'number':
        return !isNaN(Number(value))
      case 'integer':
        return Number.isInteger(Number(value))
      default:
        return true
    }
  }

  /**
   * 验证所有字段
   * @returns {boolean} 是否全部有效
   */
  const validateAll = async () => {
    validating.value = true

    try {
      const fieldNames = Object.keys(validationRules)
      const validationPromises = fieldNames.map(async (field) => {
        const error = await validateField(field, formData[field])
        if (error) {
          errors[field] = error
        } else {
          delete errors[field]
        }
        return !error
      })

      const results = await Promise.all(validationPromises)
      return results.every(result => result)

    } finally {
      validating.value = false
    }
  }

  /**
   * 验证单个字段并更新错误状态
   * @param {string} field - 字段名
   */
  const validateSingleField = async (field) => {
    const error = await validateField(field, formData[field])
    if (error) {
      errors[field] = error
    } else {
      delete errors[field]
    }
    touched[field] = true
  }

  /**
   * 处理字段变化
   * @param {string} field - 字段名
   * @param {any} value - 新值
   */
  const handleFieldChange = async (field, value) => {
    formData[field] = value

    // 如果字段已经被触摸过，立即验证
    if (touched[field]) {
      await validateSingleField(field)
    }
  }

  /**
   * 处理字段失焦
   * @param {string} field - 字段名
   */
  const handleFieldBlur = async (field) => {
    touched[field] = true
    await validateSingleField(field)
  }

  /**
   * 提交表单
   * @param {Function} submitFn - 提交函数
   * @param {Object} options - 提交选项
   * @returns {Promise} 提交结果
   */
  const handleSubmit = async (submitFn, options = {}) => {
    // 验证所有字段
    const isValid = await validateAll()

    if (!isValid) {
      // 标记所有字段为已触摸，显示错误
      Object.keys(validationRules).forEach(field => {
        touched[field] = true
      })
      throw new Error('表单验证失败')
    }

    // 提交数据
    return await submit(() => submitFn(formData), {
      successMessage: '提交成功',
      ...options
    })
  }

  /**
   * 重置表单
   */
  const resetForm = () => {
    // 重置数据
    Object.keys(formData).forEach(key => {
      formData[key] = initialData[key] || ''
    })

    // 重置状态
    Object.keys(touched).forEach(key => {
      delete touched[key]
    })

    Object.keys(errors).forEach(key => {
      delete errors[key]
    })
  }

  /**
   * 设置字段错误
   * @param {string} field - 字段名
   * @param {string} error - 错误消息
   */
  const setFieldError = (field, error) => {
    errors[field] = error
    touched[field] = true
  }

  /**
   * 设置多个字段错误
   * @param {Object} fieldErrors - 字段错误对象
   */
  const setFieldErrors = (fieldErrors) => {
    Object.keys(fieldErrors).forEach(field => {
      setFieldError(field, fieldErrors[field])
    })
  }

  /**
   * 清除字段错误
   * @param {string} field - 字段名
   */
  const clearFieldError = (field) => {
    delete errors[field]
  }

  /**
   * 清除所有错误
   */
  const clearAllErrors = () => {
    Object.keys(errors).forEach(key => {
      delete errors[key]
    })
  }

  // 计算属性
  const isValid = computed(() => {
    return Object.keys(errors).length === 0
  })

  const hasErrors = computed(() => {
    return Object.keys(errors).length > 0
  })

  const isSubmitting = computed(() => {
    return loading.value
  })

  /**
   * 获取字段的验证状态
   * @param {string} field - 字段名
   * @returns {Object} 验证状态
   */
  const getFieldState = (field) => {
    return {
      value: formData[field],
      error: errors[field],
      touched: touched[field],
      hasError: !!errors[field],
      validateStatus: errors[field] ? 'error' : touched[field] ? 'success' : '',
      help: errors[field] || ''
    }
  }

  return {
    // 数据
    formData,
    errors,
    touched,

    // 状态
    validating,
    loading,
    isValid,
    hasErrors,
    isSubmitting,
    requestError,

    // 方法
    validateField,
    validateAll,
    validateSingleField,
    handleFieldChange,
    handleFieldBlur,
    handleSubmit,
    resetForm,
    setFieldError,
    setFieldErrors,
    clearFieldError,
    clearAllErrors,
    getFieldState
  }
}

/**
 * 常用验证规则
 */
export const commonRules = {
  required: (message) => ({
    required: true,
    message: message || '此项为必填项'
  }),

  email: (message) => ({
    type: 'email',
    message: message || '请输入有效的邮箱地址'
  }),

  phone: (message) => ({
    type: 'phone',
    message: message || '请输入有效的手机号码'
  }),

  minLength: (min, message) => ({
    min,
    message: message || `长度不能少于${min}位`
  }),

  maxLength: (max, message) => ({
    max,
    message: message || `长度不能超过${max}位`
  }),

  pattern: (regex, message) => ({
    pattern: regex,
    message: message || '格式不正确'
  }),

  password: (message) => ({
    pattern: /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)[a-zA-Z\d@$!%*?&]{8,}$/,
    message: message || '密码必须包含大小写字母和数字，长度至少8位'
  }),

  username: (message) => ({
    pattern: /^[a-zA-Z0-9_]{3,20}$/,
    message: message || '用户名只能包含字母、数字和下划线，长度3-20位'
  }),

  confirmPassword: (passwordField, message) => ({
    validator: (value, formData) => {
      if (value !== formData[passwordField]) {
        return message || '两次输入的密码不一致'
      }
      return true
    }
  })
}