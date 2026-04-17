import api from './index'
import { message } from 'ant-design-vue'

/**
 * 认证相关API服务
 * 提供用户认证、授权、密码管理等功能
 */
export const authAPI = {
  /**
   * 用户登录
   * @param {Object} data - 登录数据
   * @param {string} data.email - 用户邮箱
   * @param {string} data.password - 用户密码
   * @param {boolean} data.remember - 是否记住登录状态
   * @returns {Promise} 登录响应
   */
  async login(data) {
    try {
      const response = await api.post('/auth/login/', {
        email: data.email,
        password: data.password
      })

      // 如果选择记住登录，设置更长的过期时间
      if (data.remember) {
        const expirationTime = new Date().getTime() + (30 * 24 * 60 * 60 * 1000) // 30天
        localStorage.setItem('login_expiration', expirationTime.toString())
      }

      return response
    } catch (error) {

      throw error
    }
  },

  /**
   * 用户登出
   * @param {Object} data - 登出数据
   * @param {string} data.refresh_token - 刷新令牌
   * @returns {Promise} 登出响应
   */
  async logout(data) {
    try {
      const response = await api.post('/auth/logout/', data)

      // 清除本地存储的认证信息
      this.clearAuthData()

      return response
    } catch (error) {
      // 即使登出请求失败，也要清除本地数据
      this.clearAuthData()

      throw error
    }
  },

  /**
   * 获取当前用户信息
   * @returns {Promise} 用户信息响应
   */
  async getUserInfo() {
    try {
      return await api.get('/auth/user-info/')
    } catch (error) {

      throw error
    }
  },

  /**
   * 修改密码
   * @param {Object} data - 密码修改数据
   * @param {string} data.old_password - 原密码
   * @param {string} data.new_password - 新密码
   * @param {string} data.confirm_password - 确认新密码
   * @returns {Promise} 修改密码响应
   */
  async changePassword(data) {
    try {
      const response = await api.post('/auth/change-password/', data)
      message.success('密码修改成功，请重新登录')
      return response
    } catch (error) {

      throw error
    }
  },

  /**
   * 刷新访问令牌
   * @param {Object} data - 刷新令牌数据
   * @param {string} data.refresh - 刷新令牌
   * @returns {Promise} 刷新令牌响应
   */
  async refreshToken(data) {
    try {
      return await api.post('/auth/refresh-token/', data)
    } catch (error) {

      throw error
    }
  },

  /**
   * 发送邮箱验证码
   * @param {string} email - 邮箱地址
   * @param {string} purpose - 用途 (register, reset_password, change_email)
   * @returns {Promise} 发送结果
   */
  async sendVerificationCode(email, purpose = 'register') {
    try {
      const response = await api.post('/auth/send-verification-code/', {
        email,
        purpose
      })
      message.success('验证码已发送，请查收邮箱')
      return response
    } catch (error) {

      throw error
    }
  },

  /**
   * 验证邮箱验证码
   * @param {string} email - 邮箱地址
   * @param {string} code - 验证码
   * @returns {Promise} 验证结果
   */
  async verifyEmailCode(email, code) {
    try {
      return await api.post('/auth/verify-email-code/', {
        email,
        code
      })
    } catch (error) {

      throw error
    }
  },

  /**
   * 检查邮箱是否可用
   * @param {string} email - 邮箱地址
   * @returns {Promise} 检查结果
   */
  async checkEmailAvailability(email) {
    try {
      return await api.get('/auth/check-email-availability/', {
        params: { email }
      })
    } catch (error) {

      throw error
    }
  },

  /**
   * 检查用户名是否可用
   * @param {string} username - 用户名
   * @returns {Promise} 检查结果
   */
  async checkUsernameAvailability(username) {
    try {
      return await api.get('/auth/check-username-availability/', {
        params: { username }
      })
    } catch (error) {

      throw error
    }
  },

  /**
   * 用户注册（增强版）
   * @param {Object} userData - 用户注册数据
   * @param {string} userData.username - 用户名
   * @param {string} userData.email - 邮箱
   * @param {string} userData.password - 密码
   * @param {string} userData.confirm_password - 确认密码
   * @param {string} userData.verification_code - 邮箱验证码
   * @param {boolean} userData.agree_terms - 是否同意用户协议
   * @param {string} [userData.phone] - 手机号码（可选）
   * @returns {Promise} 注册响应
   */
  async registerWithVerification(userData) {
    try {
      const response = await api.post('/auth/register/', userData)
      message.success('注册成功，请登录')
      return response
    } catch (error) {

      throw error
    }
  },

  /**
   * 用户注册
   * @param {Object} data - 注册数据
   * @param {string} data.username - 用户名
   * @param {string} data.email - 邮箱
   * @param {string} data.password - 密码
   * @param {string} data.confirm_password - 确认密码
   * @returns {Promise} 注册响应
   */
  async register(data) {
    try {
      const response = await api.post('/auth/register/', data)
      message.success('注册成功，请登录')
      return response
    } catch (error) {

      throw error
    }
  },

  /**
   * 检查邮箱是否已存在
   * @param {string} email - 邮箱地址
   * @returns {Promise} 检查结果
   */
  async checkEmailExists(email) {
    try {
      return await api.post('/auth/check-email/', { email })
    } catch (error) {

      throw error
    }
  },

  /**
   * 发送密码重置邮件
   * @param {string} email - 邮箱地址
   * @returns {Promise} 发送结果
   */
  async sendPasswordResetEmail(email) {
    try {
      const response = await api.post('/auth/password-reset/', { email })
      message.success('密码重置邮件已发送，请查收')
      return response
    } catch (error) {

      throw error
    }
  },

  /**
   * 重置密码
   * @param {Object} data - 重置密码数据
   * @param {string} data.token - 重置令牌
   * @param {string} data.password - 新密码
   * @param {string} data.confirm_password - 确认新密码
   * @returns {Promise} 重置结果
   */
  async resetPassword(data) {
    try {
      const response = await api.post('/auth/password-reset-confirm/', data)
      message.success('密码重置成功，请使用新密码登录')
      return response
    } catch (error) {

      throw error
    }
  },

  /**
   * 验证访问令牌是否有效
   * @returns {Promise<boolean>} 令牌是否有效
   */
  async validateToken() {
    try {
      const token = localStorage.getItem('access_token')
      if (!token) {
        return false
      }

      await this.getUserInfo()
      return true
    } catch (error) {
      return false
    }
  },

  /**
   * 检查登录状态是否过期
   * @returns {boolean} 是否过期
   */
  isLoginExpired() {
    const expirationTime = localStorage.getItem('login_expiration')
    if (!expirationTime) {
      return false
    }

    return new Date().getTime() > parseInt(expirationTime)
  },

  /**
   * 获取存储的访问令牌
   * @returns {string|null} 访问令牌
   */
  getStoredToken() {
    return localStorage.getItem('access_token')
  },

  /**
   * 清除认证数据
   */
  clearAuthData() {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    localStorage.removeItem('user')
    localStorage.removeItem('login_expiration')
  },

  /**
   * 获取CSRF令牌
   * @returns {Promise} CSRF令牌
   */
  async getCSRFToken() {
    try {
      return await api.get('/auth/csrf-token/')
    } catch (error) {

      throw error
    }
  },

  /**
   * 获取用户权限列表
   * @returns {Promise} 权限列表
   */
  async getUserPermissions() {
    try {
      return await api.get('/auth/permissions/')
    } catch (error) {

      throw error
    }
  },

  /**
   * 检查用户是否有特定权限
   * @param {string} permission - 权限代码
   * @returns {Promise<boolean>} 是否有权限
   */
  async hasPermission(permission) {
    try {
      const response = await api.post('/auth/check-permission/', { permission })
      return response.data.has_permission
    } catch (error) {

      return false
    }
  }
}
