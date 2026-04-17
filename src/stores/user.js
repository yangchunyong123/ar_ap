import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authAPI } from '@/api/auth'
import { message } from 'ant-design-vue'

/**
 * 用户状态管理Store
 * 管理用户认证状态、用户信息、权限等
 */
export const useUserStore = defineStore('user', () => {
  // 状态定义
  const user = ref(null)
  const isLoggedIn = ref(false)
  const token = ref(null)
  const permissions = ref([])
  const roles = ref([])
  const loading = ref(false)
  const lastActivity = ref(Date.now())

  // 计算属性
  const userInfo = computed(() => user.value)
  const hasUser = computed(() => !!user.value)
  const userRoles = computed(() => roles.value)
  const userPermissions = computed(() => permissions.value)
  const isAdmin = computed(() => {
    return roles.value.some(role => {
      if (typeof role === 'string') {
        return role === 'admin' || role === '管理员'
      }
      return role.code === 'admin'
    })
  })
  const isSuperAdmin = computed(() => {
    return roles.value.some(role => {
      if (typeof role === 'string') {
        return role === 'SUPER_ADMIN' || role === 'super_admin' || role === '超级管理员'
      }
      return role.code === 'SUPER_ADMIN' || role.code === 'super_admin'
    })
  })

  /**
   * 用户登录
   * @param {string} email - 用户邮箱
   * @param {string} password - 用户密码
   * @param {boolean} remember - 是否记住登录状态
   * @returns {Promise<boolean>} 登录是否成功
   */
  const login = async (email, password, remember = false) => {
    loading.value = true
    try {
      const response = await authAPI.login({ email, password, remember })

      if (response.code === 200) {
        const { access_token, refresh_token, user: userInfo } = response.data

        // 更新状态
        user.value = userInfo
        token.value = access_token
        isLoggedIn.value = true
        roles.value = userInfo.roles || []
        permissions.value = userInfo.permissions || []
        lastActivity.value = Date.now()

        // 保存到localStorage
        localStorage.setItem('access_token', access_token)
        localStorage.setItem('refresh_token', refresh_token)
        localStorage.setItem('user', JSON.stringify(userInfo))
        localStorage.setItem('last_activity', lastActivity.value.toString())

        // 启动活动监听
        startActivityMonitoring()

        return true
      }
      return false
    } catch (error) {

      message.error('登录失败，请检查邮箱和密码')
      return false
    } finally {
      loading.value = false
    }
  }

  /**
   * 用户登出
   * @param {boolean} showMessage - 是否显示登出消息
   */
  const logout = async (showMessage = false) => {
    loading.value = true
    try {
      const refreshToken = localStorage.getItem('refresh_token')
      if (refreshToken) {
        await authAPI.logout({ refresh_token: refreshToken })
      }
    } catch (error) {

      // 即使后端登出失败，也要清除本地状态
    } finally {
      // 清除状态
      user.value = null
      isLoggedIn.value = false
      token.value = null
      permissions.value = []
      roles.value = []
      lastActivity.value = 0

      // 清除localStorage
      authAPI.clearAuthData()

      // 停止活动监听
      stopActivityMonitoring()

      loading.value = false

      if (showMessage) {
        message.success('已安全退出登录')
      }
    }
  }

  /**
   * 初始化用户状态（从localStorage恢复）
   */
  const initUser = async () => {
    const storedToken = localStorage.getItem('access_token')
    const storedUser = localStorage.getItem('user')
    const storedActivity = localStorage.getItem('last_activity')

    if (storedToken && storedUser) {
      try {
        // 检查登录是否过期
        if (authAPI.isLoginExpired()) {
          await logout(false)
          return false
        }

        // 检查token是否有效
        const isValid = await authAPI.validateToken()
        if (!isValid) {
          await logout(false)
          return false
        }

        // 恢复用户状态
        const userData = JSON.parse(storedUser)
        user.value = userData
        token.value = storedToken
        isLoggedIn.value = true
        roles.value = userData.roles || []
        permissions.value = userData.permissions || []
        lastActivity.value = storedActivity ? parseInt(storedActivity) : Date.now()

        // 启动活动监听
        startActivityMonitoring()

        // 刷新用户信息
        await refreshUserInfo()

        return true
      } catch (error) {

        await logout(false)
        return false
      }
    }
    return false
  }

  /**
   * 刷新用户信息
   */
  const refreshUserInfo = async () => {
    try {
      const response = await authAPI.getUserInfo()
      if (response.code === 200) {
        const userInfo = response.data
        user.value = userInfo
        roles.value = userInfo.roles || []
        permissions.value = userInfo.permissions || []

        // 更新localStorage
        localStorage.setItem('user', JSON.stringify(userInfo))
      }
    } catch (error) {

    }
  }

  /**
   * 更新用户活动时间
   */
  const updateActivity = () => {
    lastActivity.value = Date.now()
    localStorage.setItem('last_activity', lastActivity.value.toString())
  }

  /**
   * 检查用户是否有特定权限
   * @param {string} permission - 权限代码
   * @returns {boolean} 是否有权限
   */
  const hasPermission = (permission) => {
    if (isSuperAdmin.value) return true
    // 支持字符串数组和对象数组两种格式
    return permissions.value.some(p => {
      if (typeof p === 'string') {
        return p === permission
      }
      return p.code === permission
    })
  }

  /**
   * 检查用户是否有特定角色
   * @param {string} role - 角色代码
   * @returns {boolean} 是否有角色
   */
  const hasRole = (role) => {
    // 支持字符串数组和对象数组两种格式
    return roles.value.some(r => {
      if (typeof r === 'string') {
        return r === role
      }
      return r.code === role
    })
  }

  /**
   * 检查用户是否有任一权限
   * @param {string[]} permissionList - 权限代码列表
   * @returns {boolean} 是否有任一权限
   */
  const hasAnyPermission = (permissionList) => {
    if (isSuperAdmin.value) return true
    return permissionList.some(permission => hasPermission(permission))
  }

  /**
   * 检查用户是否有所有权限
   * @param {string[]} permissionList - 权限代码列表
   * @returns {boolean} 是否有所有权限
   */
  const hasAllPermissions = (permissionList) => {
    if (isSuperAdmin.value) return true
    return permissionList.every(permission => hasPermission(permission))
  }

  /**
   * 检查用户是否有任一角色
   * @param {string[]} roleList - 角色代码列表
   * @returns {boolean} 是否有任一角色
   */
  const hasAnyRole = (roleList) => {
    if (isSuperAdmin.value) return true
    return roleList.some(role => hasRole(role))
  }

  /**
   * 获取存储的token
   * @returns {string|null} 存储的访问令牌
   */
  const getStoredToken = () => {
    return authAPI.getStoredToken()
  }

  // 活动监听相关
  let activityTimer = null
  const ACTIVITY_TIMEOUT = 30 * 60 * 1000 // 30分钟无活动自动登出

  /**
   * 启动活动监听
   */
  const startActivityMonitoring = () => {
    // 监听用户活动事件
    const events = ['mousedown', 'mousemove', 'keypress', 'scroll', 'touchstart', 'click']

    const activityHandler = () => {
      updateActivity()
      resetActivityTimer()
    }

    events.forEach(event => {
      document.addEventListener(event, activityHandler, true)
    })

    // 启动定时器
    resetActivityTimer()
  }

  /**
   * 停止活动监听
   */
  const stopActivityMonitoring = () => {
    if (activityTimer) {
      clearTimeout(activityTimer)
      activityTimer = null
    }
  }

  /**
   * 重置活动定时器
   */
  const resetActivityTimer = () => {
    if (activityTimer) {
      clearTimeout(activityTimer)
    }

    activityTimer = setTimeout(() => {
      if (isLoggedIn.value) {
        message.warning('长时间无操作，即将自动退出登录')
        setTimeout(() => {
          logout(true)
          window.location.href = '/login'
        }, 5000) // 5秒后自动登出
      }
    }, ACTIVITY_TIMEOUT)
  }

  /**
   * 修改密码
   * @param {Object} data - 密码修改数据
   * @returns {Promise<boolean>} 修改是否成功
   */
  const changePassword = async (data) => {
    try {
      const response = await authAPI.changePassword(data)
      if (response.code === 200) {
        // 修改密码成功后自动登出
        setTimeout(() => {
          logout(false)
          window.location.href = '/login'
        }, 2000)
        return true
      }
      return false
    } catch (error) {

      return false
    }
  }

  // 返回状态和方法
  return {
    // 状态
    user,
    isLoggedIn,
    token,
    permissions,
    roles,
    loading,
    lastActivity,

    // 计算属性
    userInfo,
    hasUser,
    userRoles,
    userPermissions,
    isAdmin,
    isSuperAdmin,

    // 方法
    login,
    logout,
    initUser,
    refreshUserInfo,
    updateActivity,
    hasPermission,
    hasRole,
    hasAnyPermission,
    hasAllPermissions,
    hasAnyRole,
    getStoredToken,
    changePassword
  }
})
