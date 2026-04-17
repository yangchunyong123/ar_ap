import api from './index'

/**
 * 仪表板统计相关API服务
 * 提供系统各模块的统计信息，包括用户数、角色数、权限数、财务数据等
 */
export const dashboardAPI = {
  /**
   * 获取仪表板统计数�?   * @returns {Promise} 统计数据响应
   */
  async getStats() {
    try {
      const response = await api.get('/finance/dashboard/stats/')
      // 由于响应拦截器已经返回了response.data，所以这里直接返回response
      return response
    } catch (error) {
      throw error
    }
  }
}

export default dashboardAPI
