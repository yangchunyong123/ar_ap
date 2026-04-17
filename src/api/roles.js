import api from './index'

export const rolesAPI = {
  // 获取角色列表
  getRoles(params) {
    return api.get('/roles/', { params })
  },
  
  // 创建角色
  createRole(data) {
    return api.post('/roles/', data)
  },
  
  // 获取角色详情
  getRole(id) {
    return api.get(`/roles/${id}/`)
  },
  
  // 更新角色
  updateRole(id, data) {
    return api.put(`/roles/${id}/`, data)
  },
  
  // 部分更新角色
  patchRole(id, data) {
    return api.patch(`/roles/${id}/`, data)
  },
  
  // 删除角色
  deleteRole(id) {
    return api.delete(`/roles/${id}/`)
  },
  
  // 切换角色状态
  toggleRoleStatus(id) {
    return api.patch(`/roles/${id}/toggle_status/`)
  },
  
  // 为角色分配用户
  assignUsers(id, data) {
    return api.post(`/roles/${id}/assign_users/`, data)
  },
  
  // 移除角色下的用户
  removeUsers(id, data) {
    return api.delete(`/roles/${id}/remove_users/`, { data })
  }
}
