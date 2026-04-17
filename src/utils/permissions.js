/**
 * 资金核销模块权限配置
 * 定义资金核销相关的权限常量和权限检查工具函数
 */

// 资金核销权限常量
export const FUND_PERMISSIONS = {
  // 资金核销主模块权限
  FUND_MODULE: 'fund',
  
  // 到款金额权限
  ARRIVAL_VIEW: 'fund:arrival:view',
  ARRIVAL_ADD: 'fund:arrival:add',
  ARRIVAL_EDIT: 'fund:arrival:edit',
  ARRIVAL_DELETE: 'fund:arrival:delete',
  ARRIVAL_VERIFY: 'fund:arrival:verify',
  ARRIVAL_EXPORT: 'fund:arrival:export',
  
  // 核销记录权限
  VERIFICATION_VIEW: 'fund:verification:view',
  VERIFICATION_ADD: 'fund:verification:add',
  VERIFICATION_EDIT: 'fund:verification:edit',
  VERIFICATION_DELETE: 'fund:verification:delete',
  VERIFICATION_REVERSE: 'fund:verification:reverse',
  VERIFICATION_EXPORT: 'fund:verification:export',
  
  // 统计报表权限
  FUND_STATISTICS: 'fund:statistics:view',
  FUND_REPORT: 'fund:report:view'
}

// 权限组合
export const FUND_PERMISSION_GROUPS = {
  // 到款金额完整权限
  ARRIVAL_FULL: [
    FUND_PERMISSIONS.ARRIVAL_VIEW,
    FUND_PERMISSIONS.ARRIVAL_ADD,
    FUND_PERMISSIONS.ARRIVAL_EDIT,
    FUND_PERMISSIONS.ARRIVAL_DELETE,
    FUND_PERMISSIONS.ARRIVAL_VERIFY,
    FUND_PERMISSIONS.ARRIVAL_EXPORT
  ],
  
  // 核销记录完整权限
  VERIFICATION_FULL: [
    FUND_PERMISSIONS.VERIFICATION_VIEW,
    FUND_PERMISSIONS.VERIFICATION_ADD,
    FUND_PERMISSIONS.VERIFICATION_EDIT,
    FUND_PERMISSIONS.VERIFICATION_DELETE,
    FUND_PERMISSIONS.VERIFICATION_REVERSE,
    FUND_PERMISSIONS.VERIFICATION_EXPORT
  ],
  
  // 资金核销所有权限
  FUND_ALL: [
    FUND_PERMISSIONS.FUND_MODULE,
    ...FUND_PERMISSION_GROUPS.ARRIVAL_FULL,
    ...FUND_PERMISSION_GROUPS.VERIFICATION_FULL,
    FUND_PERMISSIONS.FUND_STATISTICS,
    FUND_PERMISSIONS.FUND_REPORT
  ]
}

/**
 * 权限检查工具类
 */
export class FundPermissionChecker {
  constructor(userStore) {
    this.userStore = userStore
  }

  /**
   * 检查是否有资金核销模块访问权限
   * @returns {boolean}
   */
  canAccessFundModule() {
    return this.userStore.hasPermission(FUND_PERMISSIONS.FUND_MODULE)
  }

  /**
   * 检查是否有到款金额查看权限
   * @returns {boolean}
   */
  canViewArrival() {
    return this.userStore.hasPermission(FUND_PERMISSIONS.ARRIVAL_VIEW)
  }

  /**
   * 检查是否有到款金额新增权限
   * @returns {boolean}
   */
  canAddArrival() {
    return this.userStore.hasPermission(FUND_PERMISSIONS.ARRIVAL_ADD)
  }

  /**
   * 检查是否有到款金额编辑权限
   * @returns {boolean}
   */
  canEditArrival() {
    return this.userStore.hasPermission(FUND_PERMISSIONS.ARRIVAL_EDIT)
  }

  /**
   * 检查是否有到款金额删除权限
   * @returns {boolean}
   */
  canDeleteArrival() {
    return this.userStore.hasPermission(FUND_PERMISSIONS.ARRIVAL_DELETE)
  }

  /**
   * 检查是否有到款金额核销权限
   * @returns {boolean}
   */
  canVerifyArrival() {
    return this.userStore.hasPermission(FUND_PERMISSIONS.ARRIVAL_VERIFY)
  }

  /**
   * 检查是否有到款金额导出权限
   * @returns {boolean}
   */
  canExportArrival() {
    return this.userStore.hasPermission(FUND_PERMISSIONS.ARRIVAL_EXPORT)
  }

  /**
   * 检查是否有核销记录查看权限
   * @returns {boolean}
   */
  canViewVerification() {
    return this.userStore.hasPermission(FUND_PERMISSIONS.VERIFICATION_VIEW)
  }

  /**
   * 检查是否有核销记录新增权限
   * @returns {boolean}
   */
  canAddVerification() {
    return this.userStore.hasPermission(FUND_PERMISSIONS.VERIFICATION_ADD)
  }

  /**
   * 检查是否有核销记录编辑权限
   * @returns {boolean}
   */
  canEditVerification() {
    return this.userStore.hasPermission(FUND_PERMISSIONS.VERIFICATION_EDIT)
  }

  /**
   * 检查是否有核销记录删除权限
   * @returns {boolean}
   */
  canDeleteVerification() {
    return this.userStore.hasPermission(FUND_PERMISSIONS.VERIFICATION_DELETE)
  }

  /**
   * 检查是否有反核销权限
   * @returns {boolean}
   */
  canReverseVerification() {
    return this.userStore.hasPermission(FUND_PERMISSIONS.VERIFICATION_REVERSE)
  }

  /**
   * 检查是否有核销记录导出权限
   * @returns {boolean}
   */
  canExportVerification() {
    return this.userStore.hasPermission(FUND_PERMISSIONS.VERIFICATION_EXPORT)
  }

  /**
   * 检查是否有统计查看权限
   * @returns {boolean}
   */
  canViewStatistics() {
    return this.userStore.hasPermission(FUND_PERMISSIONS.FUND_STATISTICS)
  }

  /**
   * 检查是否有报表查看权限
   * @returns {boolean}
   */
  canViewReport() {
    return this.userStore.hasPermission(FUND_PERMISSIONS.FUND_REPORT)
  }

  /**
   * 检查是否有到款金额的任一操作权限
   * @returns {boolean}
   */
  hasAnyArrivalPermission() {
    return this.userStore.hasAnyPermission(FUND_PERMISSION_GROUPS.ARRIVAL_FULL)
  }

  /**
   * 检查是否有核销记录的任一操作权限
   * @returns {boolean}
   */
  hasAnyVerificationPermission() {
    return this.userStore.hasAnyPermission(FUND_PERMISSION_GROUPS.VERIFICATION_FULL)
  }

  /**
   * 检查是否有资金核销的任一权限
   * @returns {boolean}
   */
  hasAnyFundPermission() {
    return this.userStore.hasAnyPermission(FUND_PERMISSION_GROUPS.FUND_ALL)
  }

  /**
   * 获取用户在资金核销模块的权限列表
   * @returns {string[]} 权限代码列表
   */
  getUserFundPermissions() {
    const allPermissions = FUND_PERMISSION_GROUPS.FUND_ALL
    return allPermissions.filter(permission => this.userStore.hasPermission(permission))
  }

  /**
   * 检查用户是否为资金管理员（拥有所有资金权限）
   * @returns {boolean}
   */
  isFundAdmin() {
    return this.userStore.hasAllPermissions(FUND_PERMISSION_GROUPS.FUND_ALL)
  }
}

/**
 * 创建权限检查器实例
 * @param {Object} userStore - 用户状态管理实例
 * @returns {FundPermissionChecker} 权限检查器实例
 */
export function createFundPermissionChecker(userStore) {
  return new FundPermissionChecker(userStore)
}

/**
 * 权限指令工厂函数
 * 用于创建Vue指令，根据权限控制元素显示/隐藏
 * @param {Object} userStore - 用户状态管理实例
 * @returns {Object} Vue指令对象
 */
export function createPermissionDirective(userStore) {
  return {
    mounted(el, binding) {
      const { value } = binding
      if (!value) return

      let hasPermission = false
      
      if (Array.isArray(value)) {
        // 如果是数组，检查是否有任一权限
        hasPermission = userStore.hasAnyPermission(value)
      } else if (typeof value === 'string') {
        // 如果是字符串，检查单个权限
        hasPermission = userStore.hasPermission(value)
      }

      if (!hasPermission) {
        // 没有权限则隐藏元素
        el.style.display = 'none'
        // 或者移除元素
        // el.parentNode && el.parentNode.removeChild(el)
      }
    },
    
    updated(el, binding) {
      const { value } = binding
      if (!value) return

      let hasPermission = false
      
      if (Array.isArray(value)) {
        hasPermission = userStore.hasAnyPermission(value)
      } else if (typeof value === 'string') {
        hasPermission = userStore.hasPermission(value)
      }

      if (hasPermission) {
        el.style.display = ''
      } else {
        el.style.display = 'none'
      }
    }
  }
}

/**
 * 权限路由守卫
 * 检查路由访问权限
 * @param {Object} to - 目标路由
 * @param {Object} userStore - 用户状态管理实例
 * @returns {boolean} 是否有访问权限
 */
export function checkRoutePermission(to, userStore) {
  const { permissions } = to.meta || {}
  
  if (!permissions || permissions.length === 0) {
    return true
  }
  
  return userStore.hasAnyPermission(permissions)
}

// 默认导出
export default {
  FUND_PERMISSIONS,
  FUND_PERMISSION_GROUPS,
  FundPermissionChecker,
  createFundPermissionChecker,
  createPermissionDirective,
  checkRoutePermission
}