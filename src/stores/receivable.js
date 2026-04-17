import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getReceivableList, getReceivableStatistics } from '@/api/fund'

/**
 * 应收账款状态管理Store
 * 管理应收账款数据的加载、缓存和实时更新
 */
export const useReceivableStore = defineStore('receivable', () => {
  // 状态数据
  const receivableList = ref([])
  const statisticsData = ref({
    total_amount: 0,
    received_amount: 0,
    overdue_amount: 0,
  })
  const loading = ref(false)
  const lastUpdateTime = ref(null)

  // 计算属性将在后面定义
  /**
   * 加载应收账款列表数据
   * @param {Object} params - 查询参数
   */
  const loadReceivableList = async (params = {}) => {
    try {
      loading.value = true
      const response = await getReceivableList(params)
      
      if (response && response.results) {
        
        // 处理应收账款数据
        const receivableData = response.results.map((item) => {
          // 根据后端序列化器的实际字段结构进行映射
          const receivableAmount = parseFloat(item.receivable_amount || 0)  // 应收金额
          const paidAmount = parseFloat(item.total_verified_amount || 0)    // 已核销金额（即已付金额）
          const contractAmount = parseFloat(item.contract_amount || 0)      // 合同金额
          const remainingAmount = Math.max(0, receivableAmount - paidAmount)             // 剩余应收金额
          
          // 根据应收账款状态映射付款状态
          const statusMap = {
            'pending': '未付款',
            'partial': '部分付款', 
            'completed': '已付款',
            'overdue': '逾期'
          }
          
          // 使用status字段（后端返回的正确字段），如果没有则使用receivable_status，最后根据金额计算
          let paymentStatus = '未付款'
          if (item.status) {
            paymentStatus = statusMap[item.status] || '未付款'
          } else if (item.receivable_status) {
            paymentStatus = statusMap[item.receivable_status] || '未付款'
          } else {
            // 根据金额计算状态
            if (receivableAmount <= 0.01) {
              paymentStatus = '已付款'
            } else if (paidAmount > 0) {
              paymentStatus = '部分付款'
            } else {
              paymentStatus = '未付款'
            }
          }

          // 读取到期日期（优先后端字段due_date），若无则使用writeoff_date兜底
          const dueDate = item.due_date || item.writeoff_date || ''

          // 逾期判断：未付款或部分付款，且当前日期超过到期日期，且仍有剩余款
          let isOverdue = false
          if (dueDate && remainingAmount > 0) {
            const now = new Date()
            const due = new Date(dueDate)
            if (now.getTime() > due.getTime() && (paymentStatus === '未付款' || paymentStatus === '部分付款')) {
              isOverdue = true
              paymentStatus = '逾期'
            }
          }
          
          return {
            id: item.id,
            contractNumber: item.contract_no || '',
            customerName: item.customer_name || '',
            contractAmount: contractAmount,
            receivableAmount: receivableAmount,
            paidAmount: paidAmount,
            remainingAmount: remainingAmount,
            dueDate: dueDate, // 使用真实到期日期
            paymentStatus: paymentStatus,
            isOverdue,
            receivableType: '货款', // 默认为货款类型
            description: item.description || '',
            createdAt: item.created_at || '',
            updatedAt: item.updated_at || '',
            // 保留后端返回的payment_details字段，用于展开行显示
            payment_details: item.payment_details || [],
          }
        })
        
        receivableList.value = receivableData
        lastUpdateTime.value = new Date()
      }
      
      return response
    } catch (error) {
      throw error
    } finally {
      loading.value = false
    }
  }

  /**
   * 加载统计数据
   */
  const loadStatistics = async () => {
    try {
      const response = await getReceivableStatistics()
      
      if (response) {
        statisticsData.value = {
          total_amount: parseFloat(response.total_amount || 0),
          received_amount: parseFloat(response.received_amount || 0),
          overdue_amount: parseFloat(response.overdue_amount || 0),
        }
        lastUpdateTime.value = new Date()
      }
      
      return response
    } catch (error) {
      // 设置默认值以避免页面崩溃
      statisticsData.value = {
        total_amount: 0,
        received_amount: 0,
        overdue_amount: 0,
      }
      throw error
    }
  }

  /**
   * 刷新所有数据
   * 当核销记录发生变化时调用此方法
   */
  const refreshAllData = async (params = {}) => {
    try {
      // 并行加载列表和统计数据
      await Promise.all([
        loadReceivableList(params),
        loadStatistics()
      ])
    } catch (error) {
      throw error
    }
  }

  /**
   * 格式化的统计数据
   * 提供格式化后的统计数据，确保数值安全
   */
  const formattedStatistics = computed(() => {
    const stats = statisticsData.value || {}
    return {
      totalReceivable: parseFloat(stats.total_amount || 0),
      paidAmount: parseFloat(stats.received_amount || 0),
      overdueAmount: parseFloat(stats.overdue_amount || 0),
      remainingAmount: parseFloat((stats.total_amount || 0) - (stats.received_amount || 0)),
    }
  })

  /**
   * 清空数据
   */
  const clearData = () => {
    receivableList.value = []
    statisticsData.value = {
      total_amount: 0,
      received_amount: 0,
      overdue_amount: 0,
    }
    lastUpdateTime.value = null
  }

  /**
   * 检查数据是否需要刷新
   * @param {number} maxAge - 最大缓存时间（毫秒）
   */
  const needsRefresh = (maxAge = 5 * 60 * 1000) => { // 默认5分钟
    if (!lastUpdateTime.value) return true
    return Date.now() - lastUpdateTime.value.getTime() > maxAge
  }

  return {
    // 状态
    receivableList,
    statisticsData,
    formattedStatistics,
    loading,
    lastUpdateTime,
    
    // 方法
    loadReceivableList,
    loadStatistics,
    refreshAllData,
    clearData,
    needsRefresh,
  }
})
