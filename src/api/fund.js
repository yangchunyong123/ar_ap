/**
 * 资金核销相关API服务
 * 提供收款管理、核销记录、核销明细、应收账款、合同终止结算等数据接口
 * 严格按照后端API接口文档规范实现
 */
import api from './index'

// API基础路径
const API_BASE = '/finance'

// ==================== 收款管理相关API ====================

/**
 * 获取收款记录列表
 * @param {Object} params - 查询参数
 * @param {string} params.search - 搜索关键词
 * @param {number} params.customer - 客户ID过滤
 * @param {string} params.type - 收款类型过滤（prepayment, material, arrival, acceptance, warranty）
 * @param {string} params.status - 收款状态过滤（pending, partial, completed, cancelled）
 * @param {string} params.payment_date_after - 收款日期起始
 * @param {string} params.payment_date_before - 收款日期结束
 * @param {number} params.page - 页码
 * @param {number} params.page_size - 每页数量
 * @returns {Promise} API响应
 */
export function getPaymentList(params) {
  return api({
    url: `${API_BASE}/payments/`,
    method: 'get',
    params
  })
}

// ==================== 合同管理相关API ====================

/**
 * 获取客户合同列表
 * @param {Object} params - 查询参数
 * @param {string} params.customer_name - 客户名称
 * @returns {Promise} API响应
 */
export function getCustomerContracts(params) {
  return api({
    url: `${API_BASE}/contracts/`,
    method: 'get',
    params
  })
}

/**
 * 获取合同详情
 * @param {string} contractId - 合同编号
 * @returns {Promise} API响应
 */
export function getContractDetail(contractId) {
  return api({
    url: `${API_BASE}/contracts/${contractId}/`,
    method: 'get'
  })
}

/**
 * 获取合同发货批次信息
 * @param {string} contractId - 合同编号
 * @returns {Promise} API响应
 */
export function getContractDeliveries(contractId) {
  return api({
    url: `${API_BASE}/contracts/${contractId}/deliveries/`,
    method: 'get'
  })
}

/**
 * 获取预付款核销专用的合同发货批次信息
 * @param {string} contractNo - 合同编号
 * @returns {Promise} API响应
 */
export function getPrepaymentContractDeliveries(contractNo) {
  console.log('=== API调用调试 ===')
  console.log('getPrepaymentContractDeliveries接收到的contractNo:', contractNo)
  console.log('contractNo类型:', typeof contractNo)
  console.log('API_BASE值:', API_BASE)
  console.log('构建的URL:', `${API_BASE}/contracts/${contractNo}/prepayment-deliveries/`)

  return api({
    url: `${API_BASE}/contracts/${contractNo}/prepayment-deliveries/`,
    method: 'get'
  })
}

/**
 * 获取收款记录详情
 * @param {number} id - 收款记录ID
 * @returns {Promise} API响应
 */
export function getPaymentDetail(id) {
  return api({
    url: `${API_BASE}/payments/${id}/`,
    method: 'get'
  })
}

/**
 * 创建收款记录
 * @param {Object} data - 收款记录数据
 * @param {number} data.customer - 客户ID
 * @param {string} data.type - 收款类型
 * @param {number} data.amount - 收款金额
 * @param {string} data.payment_date - 收款日期
 * @param {string} data.payment_method - 收款方式
 * @param {string} data.description - 描述
 * @returns {Promise} API响应
 */
export function createPayment(data) {
  return api({
    url: `${API_BASE}/payments/`,
    method: 'post',
    data
  })
}

/**
 * 更新收款记录
 * @param {number} id - 收款记录ID
 * @param {Object} data - 更新数据
 * @returns {Promise} API响应
 */
export function updatePayment(id, data) {
  return api({
    url: `${API_BASE}/payments/${id}/`,
    method: 'put',
    data
  })
}

/**
 * 删除收款记录
 * @param {number} id - 收款记录ID
 * @returns {Promise} API响应
 */
export function deletePayment(id) {
  return api({
    url: `${API_BASE}/payments/${id}/`,
    method: 'delete'
  })
}

// ==================== 应收账款相关API ====================

/**
 * 获取应收账款统计数据
 * @param {Object} params - 查询参数
 * @returns {Promise} API响应
 */
export function getReceivableStatistics(params) {
  return api({
    url: `${API_BASE}/receivables/stats/`,
    method: 'get',
    params
  })
}

/**
 * 获取应收账款列表
 * @param {Object} params - 查询参数
 * @param {string} params.search - 搜索关键词
 * @param {number} params.customer - 客户ID过滤
 * @param {string} params.type - 应收类型过滤（prepayment, material, arrival, acceptance, warranty）
 * @param {string} params.status - 应收状态过滤（pending, partial, completed, overdue）
 * @param {string} params.due_date_after - 到期日期起始
 * @param {string} params.due_date_before - 到期日期结束
 * @param {number} params.page - 页码
 * @param {number} params.page_size - 每页数量
 * @returns {Promise} API响应
 */
export function getReceivableList(params) {
  return api({
    url: `${API_BASE}/receivables/`,
    method: 'get',
    params
  })
}

/**
 * 获取应收账款详情
 * @param {number} id - 应收账款ID
 * @returns {Promise} API响应
 */
export function getReceivableDetail(id) {
  return api({
    url: `${API_BASE}/receivables/${id}/`,
    method: 'get'
  })
}

/**
 * 创建应收账款
 * @param {Object} data - 应收账款数据
 * @param {number} data.customer - 客户ID
 * @param {string} data.type - 应收类型
 * @param {number} data.amount - 应收金额
 * @param {string} data.due_date - 到期日期
 * @param {string} data.description - 描述
 * @returns {Promise} API响应
 */
export function createReceivable(data) {
  return api({
    url: `${API_BASE}/receivables/`,
    method: 'post',
    data
  })
}

/**
 * 更新应收账款
 * @param {number} id - 应收账款ID
 * @param {Object} data - 更新数据
 * @returns {Promise} API响应
 */
export function updateReceivable(id, data) {
  return api({
    url: `${API_BASE}/receivables/${id}/`,
    method: 'put',
    data
  })
}

/**
 * 删除应收账款
 * @param {number} id - 应收账款ID
 * @returns {Promise} API响应
 */
export function deleteReceivable(id) {
  return api({
    url: `${API_BASE}/receivables/${id}/`,
    method: 'delete'
  })
}

// ==================== 核销记录相关API ====================

/**
 * 获取核销记录列表
 * @param {Object} params - 查询参数
 * @param {string} params.search - 搜索关键词
 * @param {number} params.payment - 收款记录ID过滤
 * @param {number} params.receivable - 应收账款ID过滤
 * @param {string} params.verification_type - 核销类型过滤（forward, reverse）
 * @param {string} params.verification_date_after - 核销日期起始
 * @param {string} params.verification_date_before - 核销日期结束
 * @param {number} params.page - 页码
 * @param {number} params.page_size - 每页数量
 * @returns {Promise} API响应
 */
export function getVerificationList(params) {
  return api({
    url: `${API_BASE}/verifications/`,
    method: 'get',
    params
  })
}

/**
 * 获取核销记录详情
 * @param {number} id - 核销记录ID
 * @returns {Promise} API响应
 */
export function getVerificationDetail(id) {
  return api({
    url: `${API_BASE}/verifications/${id}/`,
    method: 'get'
  })
}

/**
 * 创建核销记录（正向核销）
 * @param {Object} data - 核销数据
 * @param {number} data.payment - 收款记录ID
 * @param {number} data.receivable - 应收账款ID
 * @param {number} data.amount - 核销金额
 * @param {string} data.description - 核销说明
 * @returns {Promise} API响应
 */
export function createVerification(data) {
  return api({
    url: `${API_BASE}/verifications/`,
    method: 'post',
    data
  })
}

/**
 * 反核销操作
 * @param {number} id - 核销记录ID
 * @param {Object} data - 反核销数据
 * @param {string} data.description - 反核销说明
 * @returns {Promise} API响应
 */
export function reverseVerification(id, data) {
  return api({
    url: `${API_BASE}/verifications/${id}/reverse/`,
    method: 'post',
    data
  })
}

// ==================== 收款核销状态查询API ====================

/**
 * 查询收款核销状态
 * @param {Object} params - 查询参数
 * @param {number} params.payment_id - 收款记录ID
 * @returns {Promise} API响应
 */
export function getPaymentVerificationStatus(params) {
  return api({
    url: `${API_BASE}/payment-verification-status/`,
    method: 'get',
    params
  })
}

/**
 * 获取收款记录的核销详情
 * @param {number} paymentId - 收款记录ID
 * @returns {Promise} API响应
 */
export function getPaymentVerificationDetail(paymentId) {
  return api({
    url: `${API_BASE}/payments/${paymentId}/writeoff_status/`,
    method: 'get'
  })
}

/**
 * 获取合同的核销详情（按款项类型分组）
 * @param {Object} params - 查询参数
 * @param {string} params.contract_no - 合同编号
 * @param {string} params.customer_name - 客户名称（可选）
 * @returns {Promise} API响应
 */
export function getContractVerificationDetails(params) {
  return api({
    url: `${API_BASE}/verification-items/`,
    method: 'get',
    params: {
      ...params,
      page_size: 1000 // 获取所有相关记录
    }
  })
}

// ==================== 统计相关API ====================

// ==================== 客户付款比例配置API ====================

/**
 * 获取客户付款比例配置列表
 * @param {Object} params - 查询参数
 * @param {string} params.search - 搜索关键词
 * @param {string} params.customer_name - 客户名称过滤
 * @param {string} params.contract_no - 合同编号过滤
 * @param {boolean} params.is_active - 是否激活状态过滤
 * @param {boolean} params.is_default - 是否默认配置过滤
 * @param {number} params.page - 页码
 * @param {number} params.page_size - 每页数量
 * @returns {Promise} API响应
 */
export function getCustomerPaymentRatios(params) {
  return api({
    url: `${API_BASE}/customer-payment-ratios/`,
    method: 'get',
    params
  })
}

/**
 * 获取客户付款比例配置详情
 * @param {number} id - 配置ID
 * @returns {Promise} API响应
 */
export function getCustomerPaymentRatioDetail(id) {
  return api({
    url: `${API_BASE}/customer-payment-ratios/${id}/`,
    method: 'get'
  })
}

/**
 * 创建客户付款比例配置
 * @param {Object} data - 配置数据
 * @param {string} data.customer_name - 客户名称
 * @param {string} data.contract_no - 合同编号（可选）
 * @param {number} data.prepayment_ratio - 预付款比例
 * @param {number} data.material_ratio - 备料款比例
 * @param {number} data.arrival_ratio - 到货款比例
 * @param {number} data.acceptance_ratio - 验收款比例
 * @param {number} data.warranty_ratio - 质保款比例
 * @param {boolean} data.is_active - 是否激活
 * @param {boolean} data.is_default - 是否默认配置
 * @returns {Promise} API响应
 */
export function createCustomerPaymentRatio(data) {
  return api({
    url: `${API_BASE}/customer-payment-ratios/`,
    method: 'post',
    data
  })
}

/**
 * 更新客户付款比例配置
 * @param {number} id - 配置ID
 * @param {Object} data - 更新数据
 * @returns {Promise} API响应
 */
export function updateCustomerPaymentRatio(id, data) {
  return api({
    url: `${API_BASE}/customer-payment-ratios/${id}/`,
    method: 'put',
    data
  })
}

/**
 * 删除客户付款比例配置
 * @param {number} id - 配置ID
 * @returns {Promise} API响应
 */
export function deleteCustomerPaymentRatio(id) {
  return api({
    url: `${API_BASE}/customer-payment-ratios/${id}/`,
    method: 'delete'
  })
}

/**
 * 智能获取客户的付款比例配置
 * @param {Object} params - 查询参数
 * @param {string} params.customer_name - 客户名称
 * @param {string} params.contract_no - 合同编号（可选）
 * @returns {Promise} API响应
 */
export function getCustomerRatios(params) {
  return api({
    url: `${API_BASE}/customer-payment-ratios/get_customer_ratios/`,
    method: 'get',
    params
  })
}

/**
 * 激活客户付款比例配置
 * @param {number} id - 配置ID
 * @returns {Promise} API响应
 */
export function activateCustomerPaymentRatio(id) {
  return api({
    url: `${API_BASE}/customer-payment-ratios/${id}/activate/`,
    method: 'post'
  })
}

/**
 * 停用客户付款比例配置
 * @param {number} id - 配置ID
 * @returns {Promise} API响应
 */
export function deactivateCustomerPaymentRatio(id) {
  return api({
    url: `${API_BASE}/customer-payment-ratios/${id}/deactivate/`,
    method: 'post'
  })
}

// ==================== 统计相关API ====================

/**
 * 获取资金统计数据
 * @param {Object} params - 查询参数
 * @returns {Promise} API响应
 */
export function getFundStatistics(params) {
  const mockData = {
    code: 200,
    message: '获取成功',
    data: {
      totalArrivalAmount: 583598.90,
      totalVerificationAmount: 345120.00,
      remainingAmount: 238478.90,
      verificationRate: 59.15,
      monthlyData: [
        { month: '2025-01', arrivalAmount: 120000.00, verificationAmount: 80000.00 },
        { month: '2025-02', arrivalAmount: 150000.00, verificationAmount: 90000.00 },
        { month: '2025-03', arrivalAmount: 180000.00, verificationAmount: 120000.00 },
        { month: '2025-04', arrivalAmount: 133598.90, verificationAmount: 55120.00 }
      ]
    }
  }

  return Promise.resolve(mockData)
}

/**
 * 获取收款类型统计
 * @param {Object} params - 查询参数
 * @param {string} params.start_date - 开始日期
 * @param {string} params.end_date - 结束日期
 * @returns {Promise} API响应
 */
export function getPaymentTypeStatistics(params) {
  return api({
    url: `${API_BASE}/statistics/payment-types/`,
    method: 'get',
    params
  })
}

/**
 * 获取核销状态统计
 * @param {Object} params - 查询参数
 * @param {string} params.start_date - 开始日期
 * @param {string} params.end_date - 结束日期
 * @returns {Promise} API响应
 */
export function getVerificationStatusStatistics(params) {
  return api({
    url: `${API_BASE}/statistics/verification-status/`,
    method: 'get',
    params
  })
}

/**
 * 获取客户统计
 * @param {Object} params - 查询参数
 * @param {string} params.start_date - 开始日期
 * @param {string} params.end_date - 结束日期
 * @returns {Promise} API响应
 */
export function getCustomerStatistics(params) {
  return api({
    url: `${API_BASE}/statistics/customers/`,
    method: 'get',
    params
  })
}

/**
 * 获取月度趋势统计
 * @param {Object} params - 查询参数
 * @param {string} params.start_date - 开始日期
 * @param {string} params.end_date - 结束日期
 * @returns {Promise} API响应
 */
export function getMonthlyTrendStatistics(params) {
  return api({
    url: `${API_BASE}/statistics/monthly-trend/`,
    method: 'get',
    params
  })
}

// ==================== 合同终止结算相关API ====================

/**
 * 获取合同终止结算列表
 * @param {Object} params - 查询参数
 * @param {string} params.contract_id - 合同编号
 * @param {string} params.customer_name - 客户名称
 * @param {string} params.status - 结算状态（pending, settled）
 * @param {string} params.settlement_type - 结算类型（refund, collection）
 * @param {number} params.page - 页码
 * @param {number} params.page_size - 每页数量
 * @returns {Promise} API响应
 */
export function getContractSettlements(params) {
  return api({
    url: `${API_BASE}/contract-settlements/`,
    method: 'get',
    params
  })
}

/**
 * 获取合同终止结算详情
 * @param {number} id - 结算记录ID
 * @returns {Promise} API响应
 */
export function getContractSettlementDetail(id) {
  return api({
    url: `${API_BASE}/contract-settlements/${id}/`,
    method: 'get'
  })
}

/**
 * 创建合同终止结算
 * @param {Object} data - 结算记录数据
 * @param {string} data.contract_no - 合同编号
 * @param {number} data.receivable_amount - 应收总额
 * @param {number} data.prepayment_amount - 预收总额
 * @param {number} data.settlement_amount - 结算金额
 * @param {string} data.settlement_type - 结算类型（refund, collection）
 * @param {string} data.description - 备注
 * @returns {Promise} API响应
 */
export function createContractSettlement(data) {
  return api({
    url: `${API_BASE}/contract-settlements/`,
    method: 'post',
    data
  })
}

/**
 * 处理合同终止结算
 * @param {number} id - 结算记录ID
 * @returns {Promise} API响应
 */
export function processSettlement(id) {
  return api({
    url: `${API_BASE}/contract-settlements/${id}/process_settlement/`,
    method: 'post'
  })
}

/**
 * 获取可结算合同列表
 * @param {Object} params - 查询参数
 * @param {string} params.status - 合同状态
 * @returns {Promise} API响应
 */
export function getContractList(params) {
  return api({
    url: `${API_BASE}/contracts/`,
    method: 'get',
    params
  })
}

/**
 * 获取合同终止结算可用合同列表
 * @param {Object} params - 查询参数
 * @param {string} params.status - 合同状态（0-执行中）
 * @returns {Promise} API响应
 */
export function getSettlementContractList(params) {
  return api({
    url: `${API_BASE}/settlement-contracts/`,
    method: 'get',
    params
  })
}

/**
 * 计算合同终止结算金额
 * @param {string} contractNo - 合同编号
 * @returns {Promise} API响应
 */
export function calculateSettlement(contractNo) {
  return api({
    url: `${API_BASE}/contract-settlements/calculate_settlement/`,
    method: 'post',
    data: { contract_no: contractNo }
  })
}

// ==================== 合同变更管理相关API ====================

/**
 * 获取合同变更列表
 * @param {Object} params - 查询参数
 * @param {string} params.search - 搜索关键词
 * @param {string} params.contract - 合同编号过滤
 * @param {string} params.status - 状态过滤（draft, pending, approved, rejected）
 * @param {string} params.amendment_type - 变更类型过滤（price, quantity, delivery, other）
 * @param {string} params.created_at_after - 创建日期起始
 * @param {string} params.created_at_before - 创建日期结束
 * @param {number} params.page - 页码
 * @param {number} params.page_size - 每页数量
 * @returns {Promise} API响应
 */
export function getContractAmendmentList(params) {
  console.log('=== API调用调试 ===')
  console.log('getContractAmendmentList接收到的params:', params)
  console.log('API_BASE值:', API_BASE)
  console.log('构造的URL:', `${API_BASE}/contract-amendments/`)

  return api({
    url: `${API_BASE}/contract-amendments/`,
    method: 'get',
    params
  })
}

/**
 * 获取合同变更详情
 * @param {number} id - 变更记录ID
 * @returns {Promise} API响应
 */
export function getContractAmendmentDetail(id) {
  return api({
    url: `${API_BASE}/contract-amendments/${id}/`,
    method: 'get'
  })
}

/**
 * 创建合同变更
 * @param {Object} data - 变更数据
 * @param {string} data.contract - 合同编号
 * @param {string} data.amendment_no - 变更编号
 * @param {string} data.amendment_type - 变更类型
 * @param {string} data.title - 变更标题
 * @param {string} data.description - 变更描述
 * @param {number} data.amount_change - 金额变更
 * @param {string} data.effective_date - 生效日期
 * @returns {Promise} API响应
 */
export function createContractAmendment(data) {
  return api({
    url: `${API_BASE}/contract-amendments/`,
    method: 'post',
    data
  })
}

/**
 * 更新合同变更
 * @param {number} id - 变更记录ID
 * @param {Object} data - 更新数据
 * @returns {Promise} API响应
 */
export function updateContractAmendment(id, data) {
  return api({
    url: `${API_BASE}/contract-amendments/${id}/`,
    method: 'patch',
    data
  })
}

/**
 * 删除合同变更
 * @param {number} id - 变更记录ID
 * @returns {Promise} API响应
 */
export function deleteContractAmendment(id) {
  return api({
    url: `${API_BASE}/contract-amendments/${id}/`,
    method: 'delete'
  })
}

/**
 * 审批合同变更
 * @param {number} id - 变更记录ID
 * @param {Object} data - 审批数据
 * @param {string} data.action - 审批动作（approve, reject）
 * @param {string} data.comment - 审批意见
 * @returns {Promise} API响应
 */
export function approveContractAmendment(id, data) {
  return api({
    url: `${API_BASE}/contract-amendments/${id}/approve/`,
    method: 'post',
    data
  })
}

/**
 * 获取合同变更统计分析
 * @param {Object} params - 查询参数
 * @param {string} params.start_date - 开始日期
 * @param {string} params.end_date - 结束日期
 * @returns {Promise} API响应
 */
export function getContractAmendmentAnalysis(params) {
  return api({
    url: `${API_BASE}/contract-amendment-analysis/`,
    method: 'get',
    params
  })
}

/**
 * 处理合同变更核销
 * @param {number} id - 变更记录ID
 * @param {Object} data - 核销处理数据
 * @param {string} data.processing_date - 处理日期
 * @param {number} data.writeoff_amount - 核销金额
 * @param {string} data.notes - 处理备注
 * @returns {Promise} API响应
 */
export function processContractAmendmentWriteoff(id, data) {
  return api({
    url: `${API_BASE}/contract-amendments/${id}/process_writeoff/`,
    method: 'post',
    data
  })
}

// ==================== 核销执行管理相关API ====================

/**
 * 获取核销执行列表
 * @param {Object} params - 查询参数
 * @param {string} params.search - 搜索关键词
 * @param {string} params.contract - 合同编号过滤
 * @param {string} params.contract_amendment - 变更编号过滤
 * @param {string} params.status - 状态过滤（pending, executed, cancelled）
 * @param {string} params.writeoff_type - 核销类型过滤（prepayment, material, arrival, acceptance, warranty）
 * @param {string} params.created_at_after - 创建日期起始
 * @param {string} params.created_at_before - 创建日期结束
 * @param {number} params.page - 页码
 * @param {number} params.page_size - 每页数量
 * @returns {Promise} API响应
 */
export function getPrepaymentWriteOffList(params) {
  return api({
    url: `${API_BASE}/prepayment-writeoffs/`,
    method: 'get',
    params
  })
}

/**
 * 获取核销执行详情
 * @param {number} id - 核销记录ID
 * @returns {Promise} API响应
 */
export function getPrepaymentWriteOffDetail(id) {
  return api({
    url: `${API_BASE}/prepayment-writeoffs/${id}/`,
    method: 'get'
  })
}

/**
 * 创建核销执行
 * @param {Object} data - 核销数据
 * @param {string} data.contract - 合同编号
 * @param {string} data.contract_amendment - 变更编号（可选）
 * @param {string} data.writeoff_type - 核销类型
 * @param {number} data.writeoff_amount - 核销金额
 * @param {string} data.writeoff_date - 核销日期
 * @param {string} data.description - 核销说明
 * @returns {Promise} API响应
 */
export function createPrepaymentWriteOff(data) {
  return api({
    url: `${API_BASE}/prepayment-writeoffs/`,
    method: 'post',
    data
  })
}

/**
 * 更新核销执行
 * @param {number} id - 核销记录ID
 * @param {Object} data - 更新数据
 * @returns {Promise} API响应
 */
export function updatePrepaymentWriteOff(id, data) {
  return api({
    url: `${API_BASE}/prepayment-writeoffs/${id}/`,
    method: 'put',
    data
  })
}

/**
 * 删除核销执行
 * @param {number} id - 核销记录ID
 * @returns {Promise} API响应
 */
export function deletePrepaymentWriteOff(id) {
  return api({
    url: `${API_BASE}/prepayment-writeoffs/${id}/`,
    method: 'delete'
  })
}

/**
 * 执行核销
 * @param {number} id - 核销记录ID
 * @param {Object} data - 执行数据
 * @param {string} data.comment - 执行备注
 * @returns {Promise} API响应
 */
export function executePrepaymentWriteOff(id, data) {
  return api({
    url: `${API_BASE}/prepayment-writeoffs/${id}/execute/`,
    method: 'post',
    data
  })
}

/**
 * 取消核销
 * @param {number} id - 核销记录ID
 * @param {Object} data - 取消数据
 * @param {string} data.reason - 取消原因
 * @returns {Promise} API响应
 */
export function cancelPrepaymentWriteOff(id, data) {
  return api({
    url: `${API_BASE}/prepayment-writeoffs/${id}/cancel/`,
    method: 'post',
    data
  })
}

/**
 * 获取核销执行统计分析
 * @param {Object} params - 查询参数
 * @param {string} params.start_date - 开始日期
 * @param {string} params.end_date - 结束日期
 * @returns {Promise} API响应
 */
export function getPrepaymentWriteOffAnalysis(params) {
  return api({
    url: `${API_BASE}/prepayment-writeoff-analysis/`,
    method: 'get',
    params
  })
}

// ==================== 补交管理相关API ====================

/**
 * 获取补交管理列表
 * @param {Object} params - 查询参数
 * @param {string} params.search - 搜索关键词
 * @param {string} params.contract - 合同编号过滤
 * @param {string} params.contract_amendment - 变更编号过滤
 * @param {string} params.status - 状态过滤（pending, confirmed, cancelled）
 * @param {string} params.payment_method - 支付方式过滤（bank_transfer, cash, check, other）
 * @param {string} params.created_at_after - 创建日期起始
 * @param {string} params.created_at_before - 创建日期结束
 * @param {number} params.page - 页码
 * @param {number} params.page_size - 每页数量
 * @returns {Promise} API响应
 */
export function getSupplementaryPaymentList(params) {
  return api({
    url: `${API_BASE}/supplementary-payments/`,
    method: 'get',
    params
  })
}

/**
 * 获取补交管理详情
 * @param {number} id - 补交记录ID
 * @returns {Promise} API响应
 */
export function getSupplementaryPaymentDetail(id) {
  return api({
    url: `${API_BASE}/supplementary-payments/${id}/`,
    method: 'get'
  })
}

/**
 * 创建补交管理
 * @param {Object} data - 补交数据
 * @param {string} data.contract - 合同编号
 * @param {string} data.contract_amendment - 变更编号（可选）
 * @param {number} data.amount - 补交金额
 * @param {string} data.payment_method - 支付方式
 * @param {string} data.due_date - 到期日期
 * @param {string} data.description - 补交说明
 * @returns {Promise} API响应
 */
export function createSupplementaryPayment(data) {
  return api({
    url: `${API_BASE}/supplementary-payments/`,
    method: 'post',
    data
  })
}

/**
 * 更新补交管理
 * @param {number} id - 补交记录ID
 * @param {Object} data - 更新数据
 * @returns {Promise} API响应
 */
export function updateSupplementaryPayment(id, data) {
  return api({
    url: `${API_BASE}/supplementary-payments/${id}/`,
    method: 'put',
    data
  })
}

/**
 * 删除补交管理
 * @param {number} id - 补交记录ID
 * @returns {Promise} API响应
 */
export function deleteSupplementaryPayment(id) {
  return api({
    url: `${API_BASE}/supplementary-payments/${id}/`,
    method: 'delete'
  })
}

/**
 * 确认补交
 * @param {number} id - 补交记录ID
 * @param {Object} data - 确认数据
 * @param {string} data.payment_date - 实际支付日期
 * @param {string} data.comment - 确认备注
 * @returns {Promise} API响应
 */
export function confirmSupplementaryPayment(id, data) {
  return api({
    url: `${API_BASE}/supplementary-payments/${id}/confirm/`,
    method: 'post',
    data
  })
}

/**
 * 取消补交
 * @param {number} id - 补交记录ID
 * @param {Object} data - 取消数据
 * @param {string} data.reason - 取消原因
 * @returns {Promise} API响应
 */
export function cancelSupplementaryPayment(id, data) {
  return api({
    url: `${API_BASE}/supplementary-payments/${id}/cancel/`,
    method: 'post',
    data
  })
}

/**
 * 退回合同变更管理
 * @param {number} id - 补交记录ID
 * @returns {Promise} API响应
 */
export function returnToAmendment(id) {
  return api({
    url: `${API_BASE}/supplementary-payments/${id}/return_to_amendment/`,
    method: 'post'
  })
}
