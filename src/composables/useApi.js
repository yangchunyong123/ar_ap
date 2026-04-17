import { ref, reactive, computed } from 'vue'
import { message } from 'ant-design-vue'
import { useRequest } from './useRequest'

/**
 * API状态管理组合式函数
 * 提供统一的API调用状态管理
 */
export function useApi() {
  // API调用状态
  const apiStates = reactive({})

  /**
   * 创建API调用状态
   * @param {string} key - API标识
   * @returns {Object} API状态对象
   */
  const createApiState = (key) => {
    if (!apiStates[key]) {
      apiStates[key] = {
        loading: ref(false),
        error: ref(null),
        data: ref(null),
        lastUpdated: ref(null)
      }
    }
    return apiStates[key]
  }

  /**
   * 执行API调用
   * @param {string} key - API标识
   * @param {Function} apiCall - API调用函数
   * @param {Object} options - 配置选项
   * @returns {Promise} API调用结果
   */
  const executeApi = async (key, apiCall, options = {}) => {
    const state = createApiState(key)
    const {
      showLoading = true,
      showError = true,
      showSuccess = false,
      successMessage,
      cache = false,
      cacheTime = 5 * 60 * 1000, // 5分钟缓存
      retry = 0,
      retryDelay = 1000
    } = options

    // 检查缓存
    if (cache && state.data.value && state.lastUpdated.value) {
      const now = Date.now()
      const timeDiff = now - state.lastUpdated.value
      if (timeDiff < cacheTime) {
        return state.data.value
      }
    }

    let attempt = 0

    const executeWithRetry = async () => {
      try {
        state.loading.value = true
        state.error.value = null

        if (showLoading) {
          message.loading(`${key} 加载中...`)
        }

        const result = await apiCall()

        // 保存结果
        state.data.value = result
        state.lastUpdated.value = Date.now()

        if (showSuccess && successMessage) {
          message.success(successMessage)
        }

        return result

      } catch (error) {

        state.error.value = error

        // 重试逻辑
        if (attempt < retry) {
          attempt++

          await new Promise(resolve => setTimeout(resolve, retryDelay))
          return executeWithRetry()
        }

        // 错误处理
        if (showError) {
          handleApiError(error, key)
        }

        throw error

      } finally {
        state.loading.value = false
        if (showLoading) {
          message.destroy()
        }
      }
    }

    return executeWithRetry()
  }

  /**
   * 处理API错误
   * @param {Error} error - 错误对象
   * @param {string} apiKey - API标识
   */
  const handleApiError = (error, apiKey) => {
    let errorMessage = '操作失败'

    if (error.response) {
      const { status, data } = error.response

      switch (status) {
        case 400:
          errorMessage = data.message || data.detail || '请求参数错误'
          break
        case 401:
          errorMessage = '登录已过期，请重新登录'
          break
        case 403:
          errorMessage = '权限不足，无法执行此操作'
          break
        case 404:
          errorMessage = '请求的资源不存在'
          break
        case 422:
          errorMessage = data.message || '数据验证失败'
          break
        case 429:
          errorMessage = '请求过于频繁，请稍后再试'
          break
        case 500:
          errorMessage = '服务器内部错误，请稍后重试'
          break
        default:
          errorMessage = data.message || data.detail || `请求失败 (${status})`
      }
    } else if (error.request) {
      errorMessage = '网络连接失败，请检查网络设置'
    } else {
      errorMessage = error.message || '未知错误'
    }

    message.error(`${apiKey}: ${errorMessage}`)
  }

  /**
   * 获取API状态
   * @param {string} key - API标识
   * @returns {Object} API状态
   */
  const getApiState = (key) => {
    return createApiState(key)
  }

  /**
   * 重置API状态
   * @param {string} key - API标识
   */
  const resetApiState = (key) => {
    if (apiStates[key]) {
      apiStates[key].loading.value = false
      apiStates[key].error.value = null
      apiStates[key].data.value = null
      apiStates[key].lastUpdated.value = null
    }
  }

  /**
   * 清除API缓存
   * @param {string} key - API标识
   */
  const clearApiCache = (key) => {
    if (apiStates[key]) {
      apiStates[key].data.value = null
      apiStates[key].lastUpdated.value = null
    }
  }

  /**
   * 清除所有API缓存
   */
  const clearAllCache = () => {
    Object.keys(apiStates).forEach(key => {
      clearApiCache(key)
    })
  }

  return {
    apiStates,
    executeApi,
    getApiState,
    resetApiState,
    clearApiCache,
    clearAllCache
  }
}

/**
 * 列表数据管理组合式函数
 * 专门用于管理列表数据的加载、分页、搜索等
 */
export function useListApi(apiCall, options = {}) {
  const {
    pageSize = 10,
    autoLoad = true,
    searchDelay = 500
  } = options

  // 列表状态
  const loading = ref(false)
  const data = ref([])
  const total = ref(0)
  const current = ref(1)
  const searchText = ref('')
  const filters = reactive({})
  const sorter = reactive({})

  // 搜索防抖定时器
  let searchTimer = null

  /**
   * 加载数据
   * @param {Object} params - 请求参数
   */
  const loadData = async (params = {}) => {
    try {
      loading.value = true

      const requestParams = {
        page: current.value,
        page_size: pageSize,
        search: searchText.value,
        ...filters,
        ...sorter,
        ...params
      }

      const result = await apiCall(requestParams)

      // 处理分页数据
      if (result.results) {
        data.value = result.results
        total.value = result.count || 0
      } else {
        data.value = Array.isArray(result) ? result : []
        total.value = data.value.length
      }

    } catch (error) {

      data.value = []
      total.value = 0
      throw error
    } finally {
      loading.value = false
    }
  }

  /**
   * 刷新数据
   */
  const refresh = () => {
    return loadData()
  }

  /**
   * 重置并刷新
   */
  const reset = () => {
    current.value = 1
    searchText.value = ''
    Object.keys(filters).forEach(key => {
      delete filters[key]
    })
    Object.keys(sorter).forEach(key => {
      delete sorter[key]
    })
    return loadData()
  }

  /**
   * 处理分页变化
   * @param {number} page - 页码
   * @param {number} size - 页大小
   */
  const handlePageChange = (page, size) => {
    current.value = page
    if (size !== pageSize) {
      // 页大小变化时重置到第一页
      current.value = 1
    }
    return loadData()
  }

  /**
   * 处理搜索
   * @param {string} value - 搜索值
   */
  const handleSearch = (value) => {
    searchText.value = value
    current.value = 1 // 搜索时重置到第一页

    // 防抖处理
    if (searchTimer) {
      clearTimeout(searchTimer)
    }

    searchTimer = setTimeout(() => {
      loadData()
    }, searchDelay)
  }

  /**
   * 处理筛选变化
   * @param {Object} newFilters - 新的筛选条件
   */
  const handleFilterChange = (newFilters) => {
    Object.assign(filters, newFilters)
    current.value = 1 // 筛选时重置到第一页
    return loadData()
  }

  /**
   * 处理排序变化
   * @param {Object} newSorter - 新的排序条件
   */
  const handleSorterChange = (newSorter) => {
    Object.assign(sorter, newSorter)
    return loadData()
  }

  // 分页配置
  const pagination = computed(() => ({
    current: current.value,
    pageSize,
    total: total.value,
    showSizeChanger: true,
    showQuickJumper: true,
    showTotal: (total, range) => `第 ${range[0]}-${range[1]} 条，共 ${total} 条`,
    onChange: handlePageChange,
    onShowSizeChange: handlePageChange
  }))

  // 自动加载
  if (autoLoad) {
    loadData()
  }

  return {
    // 状态
    loading,
    data,
    total,
    current,
    searchText,
    filters,
    sorter,
    pagination,

    // 方法
    loadData,
    refresh,
    reset,
    handlePageChange,
    handleSearch,
    handleFilterChange,
    handleSorterChange
  }
}