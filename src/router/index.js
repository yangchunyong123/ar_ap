import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { message } from 'ant-design-vue'
import NProgress from 'nprogress'
import 'nprogress/nprogress.css'
import {
  HomeOutlined,
  UserOutlined,
  TeamOutlined,
  SafetyOutlined,
  SettingOutlined,
  DollarOutlined,
  AccountBookOutlined,
  AuditOutlined,
  ArrowLeftOutlined,
  FileTextOutlined,
  MoneyCollectOutlined,
  WalletOutlined,
  CalculatorOutlined,
  PieChartOutlined,
  LinkOutlined,
  ShoppingOutlined,
  ContactsOutlined,
  EditOutlined,
  CheckCircleOutlined,
  PlusCircleOutlined
} from '@ant-design/icons-vue'

// 配置进度条
NProgress.configure({
  showSpinner: false,
  minimum: 0.2,
  speed: 500
})

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/views/Login.vue'),
      meta: {
        requiresAuth: false,
        title: '用户登录',
        hideInMenu: true
      }
    },
    {
      path: '/',
      name: 'Home',
      component: () => import('@/views/Home.vue'),
      meta: {
        requiresAuth: true,
        title: '首页',
        icon: HomeOutlined,
        keepAlive: true
      }
    },
    {
      path: '/system',
      name: 'SystemManagement',
      component: () => import('@/views/SystemManagement.vue'),
      meta: {
        requiresAuth: true,
        title: '系统管理',
        icon: SettingOutlined,
        permissions: ['system']
      },
      children: [
        {
          path: 'users',
          name: 'UserManagement',
          component: () => import('@/views/system/UserManagement.vue'),
          meta: {
            requiresAuth: true,
            title: '用户管理',
            icon: UserOutlined,
            permissions: ['system:user:view'],
            keepAlive: true
          }
        },
        {
          path: 'roles',
          name: 'RoleManagement',
          component: () => import('@/views/system/RoleManagement.vue'),
          meta: {
            requiresAuth: true,
            title: '角色管理',
            icon: TeamOutlined,
            permissions: ['system:role:view'],
            keepAlive: true
          }
        },
        {
          path: 'permissions',
          name: 'PermissionManagement',
          component: () => import('@/views/system/PermissionManagement.vue'),
          meta: {
            requiresAuth: true,
            title: '权限管理',
            icon: SafetyOutlined,
            permissions: ['system:permission:view'],
            keepAlive: true
          }
        }
      ]
    },
    {
      path: '/fund-verification',
      name: 'FundVerification',
      component: () => import('@/views/fund/FundVerification.vue'),
      meta: {
        requiresAuth: true,
        title: '资金核销',
        icon: DollarOutlined,
        permissions: []
      },
      children: [
        {
          path: 'receivable-amount',
          name: 'ReceivableAmount',
          component: () => import('@/views/fund/ReceivableAmount.vue'),
          meta: {
            requiresAuth: true,
            title: '应收账款',
            icon: MoneyCollectOutlined,
            permissions: ['fund:receivable:view'],
            keepAlive: true
          }
        },
        {
          path: 'arrival-amount',
          name: 'ArrivalAmount',
          component: () => import('@/views/fund/ArrivalAmount.vue'),
          meta: {
            requiresAuth: true,
            title: '到款金额',
            icon: WalletOutlined,
            permissions: ['fund:arrival:view'],
            keepAlive: true
          }
        },
        {
          path: 'verification-record',
          name: 'VerificationRecord',
          component: () => import('@/views/fund/VerificationRecord.vue'),
          meta: {
            requiresAuth: true,
            title: '核销记录',
            icon: AuditOutlined,
            permissions: ['fund:verification:view'],
            keepAlive: true
          }
        },
        {
          path: 'contract-settlement',
          name: 'ContractSettlement',
          component: () => import('@/views/fund/ContractSettlement.vue'),
          meta: {
            requiresAuth: true,
            title: '合同终止结算',
            icon: CalculatorOutlined,
            permissions: ['fund:settlement:view'],
            keepAlive: true
          }
        },
        {
          path: 'contract-amendment',
          name: 'ContractAmendment',
          component: () => import('@/views/fund/ContractAmendment.vue'),
          meta: {
            requiresAuth: true,
            title: '合同变更管理',
            icon: EditOutlined,
            permissions: ['fund:amendment:view'],
            keepAlive: true
          }
        },
        {
          path: 'prepayment-writeoff',
          name: 'PrepaymentWriteOff',
          component: () => import('@/views/fund/PrepaymentWriteOff.vue'),
          meta: {
            requiresAuth: true,
            title: '核销执行管理',
            icon: CheckCircleOutlined,
            permissions: ['fund:writeoff:view'],
            keepAlive: true
          }
        },
        {
          path: 'supplementary-payment',
          name: 'SupplementaryPayment',
          component: () => import('@/views/fund/SupplementaryPayment.vue'),
          meta: {
            requiresAuth: true,
            title: '补交管理',
            icon: PlusCircleOutlined,
            permissions: ['fund:supplement:view'],
            keepAlive: true
          }
        },
        {
          path: 'verification-record/:id',
          name: 'VerificationRecordDetail',
          component: () => import('@/views/fund/VerificationRecordDetail.vue'),
          meta: {
            requiresAuth: true,
            title: '核销记录详情',
            hideInMenu: true,
            permissions: ['fund:verification:view']
          }
        }
      ]
    },
    {
      path: '/project-management',
      name: 'ProjectManagement',
      component: () => import('@/views/SystemManagement.vue'), // 暂时使用SystemManagement作为占位组件
      meta: {
        requiresAuth: true,
        title: '项目管理',
        icon: FileTextOutlined,
        permissions: ['project']
      },
      children: [
        {
          path: 'accounting',
          name: 'ProjectAccounting',
          component: () => import('@/views/project-management/Accounting.vue'), // 占位组件
          meta: {
            requiresAuth: true,
            title: '项目核算',
            icon: PieChartOutlined,
            permissions: ['project:accounting:view'],
            keepAlive: true
          }
        },
        {
          path: 'sales-binding',
          name: 'SalesProjectBinding',
          component: () => import('@/views/project-management/SalesProjectBinding.vue'),
          meta: {
            requiresAuth: true,
            title: '销售项目绑定',
            icon: LinkOutlined,
            permissions: ['project:sales:view'],
            keepAlive: true
          }
        },
        {
          path: 'purchase-binding',
          name: 'PurchaseProjectBinding',
          component: () => import('@/views/project-management/PurchaseProjectBinding.vue'),
          meta: {
            requiresAuth: true,
            title: '采购项目绑定',
            icon: ShoppingOutlined,
            permissions: ['project:purchase:view'],
            keepAlive: true
          }
        },
        {
          path: 'customer-summary',
          name: 'CustomerSummary',
          component: () => import('@/views/project-management/CustomerSummary.vue'),
          meta: {
            requiresAuth: true,
            title: '客户汇总',
            icon: ContactsOutlined,
            permissions: ['project:customer:view'],
            keepAlive: true
          }
        }
      ]
    },
    {
      path: '/profile',
      name: 'Profile',
      component: () => import('@/views/profile/index.vue'),
      meta: {
        requiresAuth: true,
        title: '个人中心',
        icon: UserOutlined,
        hideInMenu: true,
        keepAlive: false
      }
    },
    {
      path: '/403',
      name: 'Forbidden',
      component: () => import('@/views/error/403.vue'),
      meta: {
        requiresAuth: false,
        title: '访问被拒绝',
        hideInMenu: true
      }
    },
    {
      path: '/404',
      name: 'NotFound',
      component: () => import('@/views/error/404.vue'),
      meta: {
        requiresAuth: false,
        title: '页面不存在',
        hideInMenu: true
      }
    },
    {
      path: '/:pathMatch(.*)*',
      redirect: '/404'
    }
  ]
})

/**
 * 检查用户是否有访问权限
 * @param {Object} route - 路由对象
 * @param {Object} userStore - 用户状态管理
 * @returns {boolean} 是否有权限
 */
function hasPermission(route, userStore) {
  const { roles, permissions } = route.meta || {}

  // 如果没有设置角色和权限要求，默认允许访问
  if (!roles && !permissions) {
    return true
  }

  // 检查角色权限
  if (roles && roles.length > 0) {
    const hasRole = userStore.hasAnyRole(roles)
    if (!hasRole) {
      return false
    }
  }

  // 检查具体权限
  if (permissions && permissions.length > 0) {
    const hasPermissions = userStore.hasAnyPermission(permissions)
    if (!hasPermissions) {
      return false
    }
  }

  return true
}

/**
 * 设置页面标题
 * @param {Object} route - 路由对象
 */
function setPageTitle(route) {
  const title = route.meta?.title
  if (title) {
    document.title = `${title} - 系统平台`
  } else {
    document.title = '系统平台'
  }
}

// 全局前置守卫
router.beforeEach(async (to, from, next) => {
  // 开始进度条
  NProgress.start()

  const userStore = useUserStore()

  try {
    // 如果用户未初始化但有token，先初始化用户信息
    if (!userStore.hasUser && userStore.getStoredToken()) {
      try {
        await userStore.initUser()
      } catch (error) {

        // 清除无效token
        userStore.logout(false)
      }
    }

    // 设置页面标题
    setPageTitle(to)

    // 如果访问登录页且已登录，重定向到首页
    if (to.path === '/login' && userStore.isLoggedIn) {
      next('/')
      return
    }

    // 如果访问需要认证的页面但未登录，重定向到登录页
    if (to.meta.requiresAuth && !userStore.isLoggedIn) {
      message.warning('请先登录')
      next({
        path: '/login',
        query: { redirect: to.fullPath } // 保存重定向路径
      })
      return
    }

    // 如果已登录，检查权限
    if (userStore.isLoggedIn && to.meta.requiresAuth) {
      if (!hasPermission(to, userStore)) {
        message.error('您没有访问该页面的权限')
        next('/403')
        return
      }
    }

    // 检查路由是否存在
    if (to.matched.length === 0) {
      next('/404')
      return
    }

    next()

  } catch (error) {

    message.error('页面加载失败，请重试')
    next(false)
  }
})

// 全局后置钩子
router.afterEach((to, from) => {
  // 结束进度条
  NProgress.done()

  // 更新用户活动时间
  const userStore = useUserStore()
  if (userStore.isLoggedIn) {
    userStore.updateActivity()
  }

  // 记录页面访问日志

})

// 路由错误处理
router.onError((error) => {

  NProgress.done()
  message.error('页面加载失败，请刷新重试')
})

export default router
