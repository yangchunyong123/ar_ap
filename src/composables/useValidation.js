import { ref, computed, reactive } from 'vue'

/**
 * 数据验证组合式函数
 * 提供统一的数据验证和格式化功能
 */
export function useValidation() {

  /**
   * 验证规则定义
   */
  const rules = {
    // 必填验证
    required: (message = '此字段为必填项') => ({
      required: true,
      message,
      trigger: ['blur', 'change']
    }),

    // 邮箱验证
    email: (message = '请输入有效的邮箱地址') => ({
      type: 'email',
      message,
      trigger: ['blur', 'change']
    }),

    // 手机号验证
    phone: (message = '请输入有效的手机号码') => ({
      pattern: /^1[3-9]\d{9}$/,
      message,
      trigger: ['blur', 'change']
    }),

    // 密码验证
    password: (minLength = 6, message = `密码长度不能少于${minLength}位`) => ({
      min: minLength,
      message,
      trigger: ['blur', 'change']
    }),

    // 强密码验证
    strongPassword: (message = '密码必须包含大小写字母、数字和特殊字符，长度8-20位') => ({
      pattern: /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,20}$/,
      message,
      trigger: ['blur', 'change']
    }),

    // 确认密码验证
    confirmPassword: (passwordRef, message = '两次输入的密码不一致') => ({
      validator: (rule, value) => {
        if (value && value !== passwordRef.value) {
          return Promise.reject(new Error(message))
        }
        return Promise.resolve()
      },
      trigger: ['blur', 'change']
    }),

    // 长度验证
    length: (min, max, message) => {
      if (!message) {
        if (min && max) {
          message = `长度必须在${min}-${max}个字符之间`
        } else if (min) {
          message = `长度不能少于${min}个字符`
        } else if (max) {
          message = `长度不能超过${max}个字符`
        }
      }
      return {
        min,
        max,
        message,
        trigger: ['blur', 'change']
      }
    },

    // 数字验证
    number: (message = '请输入有效的数字') => ({
      type: 'number',
      message,
      trigger: ['blur', 'change']
    }),

    // 整数验证
    integer: (message = '请输入有效的整数') => ({
      type: 'integer',
      message,
      trigger: ['blur', 'change']
    }),

    // 范围验证
    range: (min, max, message) => {
      if (!message) {
        message = `数值必须在${min}-${max}之间`
      }
      return {
        type: 'number',
        min,
        max,
        message,
        trigger: ['blur', 'change']
      }
    },

    // URL验证
    url: (message = '请输入有效的URL地址') => ({
      type: 'url',
      message,
      trigger: ['blur', 'change']
    }),

    // 正则验证
    pattern: (regex, message = '格式不正确') => ({
      pattern: regex,
      message,
      trigger: ['blur', 'change']
    }),

    // 自定义验证
    custom: (validator, message = '验证失败') => ({
      validator: (rule, value) => {
        try {
          const result = validator(value)
          if (result === true || result === undefined) {
            return Promise.resolve()
          }
          return Promise.reject(new Error(typeof result === 'string' ? result : message))
        } catch (error) {
          return Promise.reject(new Error(message))
        }
      },
      trigger: ['blur', 'change']
    }),

    // 身份证验证
    idCard: (message = '请输入有效的身份证号码') => ({
      validator: (rule, value) => {
        if (!value) return Promise.resolve()

        // 18位身份证号码验证
        const idCardRegex = /^[1-9]\d{5}(18|19|20)\d{2}((0[1-9])|(1[0-2]))(([0-2][1-9])|10|20|30|31)\d{3}[0-9Xx]$/

        if (!idCardRegex.test(value)) {
          return Promise.reject(new Error(message))
        }

        // 校验码验证
        const factors = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
        const checkCodes = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']

        let sum = 0
        for (let i = 0; i < 17; i++) {
          sum += parseInt(value[i]) * factors[i]
        }

        const checkCode = checkCodes[sum % 11]
        if (value[17].toUpperCase() !== checkCode) {
          return Promise.reject(new Error(message))
        }

        return Promise.resolve()
      },
      trigger: ['blur', 'change']
    })
  }

  /**
   * 数据格式化函数
   */
  const formatters = {
    // 手机号格式化
    phone: (value) => {
      if (!value) return ''
      const cleaned = value.replace(/\D/g, '')
      const match = cleaned.match(/^(\d{3})(\d{4})(\d{4})$/)
      if (match) {
        return `${match[1]} ${match[2]} ${match[3]}`
      }
      return value
    },

    // 身份证格式化
    idCard: (value) => {
      if (!value) return ''
      const cleaned = value.replace(/\s/g, '')
      if (cleaned.length === 18) {
        return `${cleaned.slice(0, 6)} ${cleaned.slice(6, 14)} ${cleaned.slice(14)}`
      }
      return value
    },

    // 银行卡号格式化
    bankCard: (value) => {
      if (!value) return ''
      const cleaned = value.replace(/\s/g, '')
      return cleaned.replace(/(\d{4})(?=\d)/g, '$1 ')
    },

    // 金额格式化
    currency: (value, decimals = 2) => {
      if (!value && value !== 0) return ''
      const num = parseFloat(value)
      if (isNaN(num)) return value
      return num.toLocaleString('zh-CN', {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals
      })
    },

    // 百分比格式化
    percentage: (value, decimals = 2) => {
      if (!value && value !== 0) return ''
      const num = parseFloat(value)
      if (isNaN(num)) return value
      return `${(num * 100).toFixed(decimals)}%`
    },

    // 文件大小格式化
    fileSize: (bytes) => {
      if (!bytes && bytes !== 0) return ''
      const sizes = ['B', 'KB', 'MB', 'GB', 'TB']
      if (bytes === 0) return '0 B'
      const i = Math.floor(Math.log(bytes) / Math.log(1024))
      return `${(bytes / Math.pow(1024, i)).toFixed(2)} ${sizes[i]}`
    },

    // 时间格式化
    time: (value, format = 'YYYY-MM-DD HH:mm:ss') => {
      if (!value) return ''
      // 这里可以集成 dayjs 或其他时间库
      const date = new Date(value)
      if (isNaN(date.getTime())) return value

      const year = date.getFullYear()
      const month = String(date.getMonth() + 1).padStart(2, '0')
      const day = String(date.getDate()).padStart(2, '0')
      const hours = String(date.getHours()).padStart(2, '0')
      const minutes = String(date.getMinutes()).padStart(2, '0')
      const seconds = String(date.getSeconds()).padStart(2, '0')

      return format
        .replace('YYYY', year)
        .replace('MM', month)
        .replace('DD', day)
        .replace('HH', hours)
        .replace('mm', minutes)
        .replace('ss', seconds)
    }
  }

  /**
   * 数据验证函数
   */
  const validators = {
    // 验证邮箱
    isEmail: (value) => {
      const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
      return emailRegex.test(value)
    },

    // 验证手机号
    isPhone: (value) => {
      const phoneRegex = /^1[3-9]\d{9}$/
      return phoneRegex.test(value)
    },

    // 验证身份证
    isIdCard: (value) => {
      const idCardRegex = /^[1-9]\d{5}(18|19|20)\d{2}((0[1-9])|(1[0-2]))(([0-2][1-9])|10|20|30|31)\d{3}[0-9Xx]$/
      return idCardRegex.test(value)
    },

    // 验证URL
    isUrl: (value) => {
      try {
        new URL(value)
        return true
      } catch {
        return false
      }
    },

    // 验证强密码
    isStrongPassword: (value) => {
      const strongPasswordRegex = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,20}$/
      return strongPasswordRegex.test(value)
    },

    // 验证数字
    isNumber: (value) => {
      return !isNaN(parseFloat(value)) && isFinite(value)
    },

    // 验证整数
    isInteger: (value) => {
      return Number.isInteger(Number(value))
    },

    // 验证正整数
    isPositiveInteger: (value) => {
      const num = Number(value)
      return Number.isInteger(num) && num > 0
    },

    // 验证非负数
    isNonNegative: (value) => {
      const num = Number(value)
      return !isNaN(num) && num >= 0
    },

    // 验证范围
    isInRange: (value, min, max) => {
      const num = Number(value)
      if (isNaN(num)) return false
      return num >= min && num <= max
    },

    // 验证长度
    isValidLength: (value, min, max) => {
      if (!value) return false
      const length = String(value).length
      if (min !== undefined && length < min) return false
      if (max !== undefined && length > max) return false
      return true
    }
  }

  /**
   * 创建表单验证规则
   * @param {Object} config - 验证配置
   * @returns {Object} 验证规则对象
   */
  const createRules = (config) => {
    const formRules = {}

    Object.keys(config).forEach(field => {
      const fieldConfig = config[field]
      formRules[field] = []

      if (Array.isArray(fieldConfig)) {
        formRules[field] = fieldConfig
      } else if (typeof fieldConfig === 'object') {
        Object.keys(fieldConfig).forEach(ruleType => {
          const ruleConfig = fieldConfig[ruleType]

          if (rules[ruleType]) {
            if (Array.isArray(ruleConfig)) {
              formRules[field].push(rules[ruleType](...ruleConfig))
            } else if (typeof ruleConfig === 'object') {
              formRules[field].push(rules[ruleType](ruleConfig))
            } else {
              formRules[field].push(rules[ruleType](ruleConfig))
            }
          }
        })
      }
    })

    return formRules
  }

  /**
   * 验证单个字段
   * @param {any} value - 字段值
   * @param {Array} fieldRules - 字段验证规则
   * @returns {Promise} 验证结果
   */
  const validateField = async (value, fieldRules) => {
    for (const rule of fieldRules) {
      try {
        if (rule.required && (!value && value !== 0)) {
          throw new Error(rule.message)
        }

        if (value && rule.validator) {
          await rule.validator(rule, value)
        } else if (value && rule.pattern && !rule.pattern.test(value)) {
          throw new Error(rule.message)
        } else if (value && rule.type) {
          // 类型验证逻辑
          if (rule.type === 'email' && !validators.isEmail(value)) {
            throw new Error(rule.message)
          }
          if (rule.type === 'number' && !validators.isNumber(value)) {
            throw new Error(rule.message)
          }
          if (rule.type === 'integer' && !validators.isInteger(value)) {
            throw new Error(rule.message)
          }
          if (rule.type === 'url' && !validators.isUrl(value)) {
            throw new Error(rule.message)
          }
        }

        if (value && rule.min !== undefined && String(value).length < rule.min) {
          throw new Error(rule.message)
        }

        if (value && rule.max !== undefined && String(value).length > rule.max) {
          throw new Error(rule.message)
        }
      } catch (error) {
        return { valid: false, message: error.message }
      }
    }

    return { valid: true }
  }

  return {
    rules,
    formatters,
    validators,
    createRules,
    validateField
  }
}

/**
 * 表单验证组合式函数
 * 专门用于表单验证管理
 */
export function useFormValidation(initialRules = {}) {
  const { createRules, validateField } = useValidation()

  // 验证状态
  const errors = reactive({})
  const validating = reactive({})
  const touched = reactive({})

  // 验证规则
  const formRules = ref(createRules(initialRules))

  /**
   * 验证表单字段
   * @param {string} field - 字段名
   * @param {any} value - 字段值
   * @returns {Promise} 验证结果
   */
  const validate = async (field, value) => {
    if (!formRules.value[field]) return { valid: true }

    validating[field] = true
    touched[field] = true

    try {
      const result = await validateField(value, formRules.value[field])

      if (result.valid) {
        delete errors[field]
      } else {
        errors[field] = result.message
      }

      return result
    } finally {
      validating[field] = false
    }
  }

  /**
   * 验证整个表单
   * @param {Object} formData - 表单数据
   * @returns {Promise} 验证结果
   */
  const validateForm = async (formData) => {
    const results = await Promise.all(
      Object.keys(formRules.value).map(field =>
        validate(field, formData[field])
      )
    )

    const isValid = results.every(result => result.valid)
    return {
      valid: isValid,
      errors: { ...errors }
    }
  }

  /**
   * 清除字段错误
   * @param {string} field - 字段名
   */
  const clearError = (field) => {
    delete errors[field]
    touched[field] = false
  }

  /**
   * 清除所有错误
   */
  const clearErrors = () => {
    Object.keys(errors).forEach(field => {
      delete errors[field]
    })
    Object.keys(touched).forEach(field => {
      touched[field] = false
    })
  }

  /**
   * 设置验证规则
   * @param {Object} rules - 验证规则
   */
  const setRules = (rules) => {
    formRules.value = createRules(rules)
  }

  /**
   * 添加验证规则
   * @param {string} field - 字段名
   * @param {Array} rules - 验证规则
   */
  const addRule = (field, rules) => {
    if (!formRules.value[field]) {
      formRules.value[field] = []
    }
    formRules.value[field].push(...rules)
  }

  // 计算属性
  const hasErrors = computed(() => Object.keys(errors).length > 0)
  const isValidating = computed(() => Object.values(validating).some(Boolean))

  return {
    errors,
    validating,
    touched,
    formRules,
    hasErrors,
    isValidating,
    validate,
    validateForm,
    clearError,
    clearErrors,
    setRules,
    addRule
  }
}