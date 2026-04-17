import request from './index'

/**
 * 项目管理相关 API
 */

// ==================== 项目管理 CRUD 接口 ====================

/**
 * 添加项目
 * @param {Object} data 项目数据
 * @returns {Promise} 请求结果
 */
export const addProject = (data) => {
  return request({
    url: '/project_management/Addxm/',
    method: 'POST',
    data
  })
}

/**
 * 项目搜索/列表查询
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const searchProjects = (params) => {
  return request({
    url: '/project_management/xmserach/',
    method: 'GET',
    params
  })
}

/**
 * 项目分页查询
 * @param {number} page 页码（从1开始，每页显示10条记录）
 * @returns {Promise} 请求结果
 */
export const getProjectsByPage = (page) => {
  return request({
    url: `/project_management/XmCheck/${page}/`,
    method: 'GET'
  })
}

/**
 * 获取单个项目详情（通过搜索接口实现）
 * @param {number} id 项目ID
 * @returns {Promise} 请求结果
 */
export const getProjectDetail = (id) => {
  return request({
    url: '/project_management/xmserach/',
    method: 'GET',
    params: { id }
  })
}

/**
 * 查询指定项目的上级项目信息
 * @param {number} id 项目ID
 * @returns {Promise} 请求结果
 */
export const getParentProject = (id) => {
  return request({
    url: `/project_management/sjxmcheck/${id}/`,
    method: 'GET'
  })
}

/**
 * 上级项目搜索（分页查询）
 * @param {number} page 页码（默认为1）
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const searchParentProjects = (page = 1, params = {}) => {
  return request({
    url: `/project_management/sjxmcheck/${page}/`,
    method: 'GET',
    params
  })
}

/**
 * 获取子项目列表
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const getSubProjects = (params) => {
  return request({
    url: '/project_management/zxm/',
    method: 'GET',
    params
  })
}

/**
 * 查询OA正式系统的父项目信息（分页查询）
 * @param {number} page 页码（默认为1）
 * @returns {Promise} 请求结果
 */
export const getOAProject = (page = 1) => {
  return request({
    url: `/project_management/oaxmcheck/${page}/`,
    method: 'GET'
  })
}

/**
 * 项目绑定操作
 * @param {Object} data 绑定数据
 * @returns {Promise} 请求结果
 */
export const createProjectBinding = (data) => {
  return request({
    url: '/project_management/xm_binding/',
    method: 'POST',
    data
  })
}

/**
 * 获取项目绑定数据
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const getProjectBindingData = (params) => {
  return request({
    url: '/project_management/xmbddata/',
    method: 'GET',
    params
  })
}

/**
 * 前端销售项目绑定时选择本地上级项目的查询功能（分页查询）
 * @param {number} page 页码（默认为1）
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const searchSalesProjectParent = (page = 1, params = {}) => {
  return request({
    url: `/project_management/xsxmsjserach/${page}/`,
    method: 'GET',
    params
  })
}

/**
 * 前端销售项目绑定时选择OA项目的查询功能（分页查询）
 * @param {number} page 页码（默认为1）
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const searchSalesProjectOA = (page = 1, params = {}) => {
  return request({
    url: `/project_management/xsxmoaserach/${page}/`,
    method: 'GET',
    params
  })
}

/**
 * 前端采购项目绑定时选择本地上级项目的查询功能（分页查询）
 * @param {number} page 页码（默认为1）
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const searchPurchaseProject = (page = 1, params = {}) => {
  return request({
    url: `/project_management/cgxmcgserach/${page}/`,
    method: 'GET',
    params
  })
}

/**
 * 前端采购项目绑定时选择OA项目的查询功能（分页查询）
 * @param {number} page 页码（默认为1）
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const searchPurchaseProjectOA = (page = 1, params = {}) => {
  return request({
    url: `/project_management/cgxmoaserach/${page}/`,
    method: 'GET',
    params
  })
}

// ==================== 合同管理接口 ====================

/**
 * 搜索应收合同列表
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const searchReceivableContracts = (params) => {
  return request({
    url: '/project_management/serachysht/',
    method: 'POST',
    data: params
  })
}

/**
 * 搜索应付合同列表
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const searchPayableContracts = (params) => {
  return request({
    url: '/project_management/serachyfht/',
    method: 'POST',
    data: params
  })
}

/**
 * 查询OA应收合同
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const getOAReceivableContracts = (params) => {
  return request({
    url: '/project_management/oaxshtcheck/',
    method: 'POST',
    data: params
  })
}

/**
 * 查询OA采购合同
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const getOAPurchaseContracts = (params) => {
  return request({
    url: '/project_management/oacghtcheck/',
    method: 'POST',
    data: params
  })
}

// ==================== 客户管理接口 ====================

/**
 * 获取OA客户数据
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const getOACustomerData = (params) => {
  return request({
    url: '/project_management/oakhdata/',
    method: 'GET',
    params
  })
}

/**
 * 客户查询合同
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const getCustomerContracts = (params) => {
  return request({
    url: '/project_management/khcxht/',
    method: 'GET',
    params
  })
}

/**
 * 获取集团客户列表
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const getGroupCustomerList = (params) => {
  return request({
    url: '/project_management/check_JtkhAdd/',
    method: 'GET',
    params
  })
}

/**
 * 集团客户添加检查
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const checkGroupCustomerAdd = (params) => {
  return request({
    url: '/project_management/check_JtkhAdd/',
    method: 'GET',
    params
  })
}

/**
 * 集团客户与OA客户绑定
 * @param {Object} data 绑定数据
 * @returns {Promise} 请求结果
 */
export const bindGroupCustomerWithOA = (data) => {
  return request({
    url: '/project_management/jtkh_oakh_bind/',
    method: 'POST',
    data
  })
}

/**
 * 查询OA国内销售的客户信息（分页查询）
 * @param {number} page 页码（默认为1）
 * @returns {Promise} 请求结果
 */
export const getOACustomerDisplay = (page = 1) => {
  return request({
    url: `/project_management/oa_gnxs_kh/${page}/`,
    method: 'GET'
  })
}

// ==================== 数据同步与其他功能接口 ====================

/**
 * 获取NCC数据
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const getNCCData = (params) => {
  return request({
    url: '/project_management/nccdata/',
    method: 'GET',
    params
  })
}

/**
 * 获取NCC项目数据
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const getNCCProjectData = (params) => {
  return request({
    url: '/project_management/nccxmdata/',
    method: 'GET',
    params
  })
}

/**
 * 获取NCC合同数据
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const getNCCContractData = (params) => {
  return request({
    url: '/project_management/nccshtdata/',
    method: 'GET',
    params
  })
}

/**
 * 数据导入
 * @param {Object} data 导入数据
 * @returns {Promise} 请求结果
 */
export const importData = (data) => {
  return request({
    url: '/project_management/import_data/',
    method: 'POST',
    data
  })
}

/**
 * 数据导出
 * @param {Object} params 导出参数
 * @returns {Promise} 请求结果
 */
export const exportData = (params) => {
  return request({
    url: '/project_management/export_data/',
    method: 'GET',
    params,
    responseType: 'blob'
  })
}

// ==================== 兼容性接口（保持向后兼容） ====================

/**
 * 获取项目列表（兼容性接口）
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const getProjectList = (params) => {
  return searchProjects(params)
}

/**
 * 获取OA项目列表（兼容性接口）
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const getOAProjectList = (params) => {
  return getOACustomerData(params)
}

/**
 * 导出项目数据（兼容性接口）
 * @param {Object} params 导出参数
 * @returns {Promise} 请求结果
 */
export const exportProjectData = (params) => {
  return exportData(params)
}

/**
 * 删除项目
 * @param {number} id 项目ID
 * @returns {Promise} 请求结果
 */
export const deleteProject = (id) => {
  return request({
    url: `/project_management/delete_project/${id}/`,
    method: 'DELETE'
  })
}

/**
 * 更新项目
 * @param {number} id 项目ID
 * @param {Object} data 项目数据
 * @returns {Promise} 请求结果
 */
export const updateProject = (id, data) => {
  return request({
    url: `/project_management/update_project/${id}/`,
    method: 'PUT',
    data
  })
}

/**
 * 检查集团客户添加（兼容性接口）
 * @param {Object} params 查询参数
 * @returns {Promise} 请求结果
 */
export const addGroupCustomerCheck = (params) => {
  return checkGroupCustomerAdd(params)
}
