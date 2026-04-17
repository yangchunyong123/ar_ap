import api from './index'

export const permissionsAPI = {
  // 获取权限列表
  getPermissions(params) {
    return api.get('/permissions/', { params })
  },
  
  // 创建权限
  createPermission(data) {
    return api.post('/permissions/', data)
  },
  
  // 获取权限详情
  getPermission(id) {
    return api.get(`/permissions/${id}/`)
  },
  
  // 更新权限
  updatePermission(id, data) {
    return api.put(`/permissions/${id}/`, data)
  },
  
  // 部分更新权限
  patchPermission(id, data) {
    return api.patch(`/permissions/${id}/`, data)
  },
  
  // 删除权限
  deletePermission(id) {
    return api.delete(`/permissions/${id}/`)
  },
  
  // 切换权限状态
  togglePermissionStatus(id) {
    return api.patch(`/permissions/${id}/toggle_status/`)
  },
  
  // 获取权限树形结构
  getPermissionTree() {
    return api.get('/permissions/tree/')
  },
  
  // 获取菜单权限树
  getMenuTree() {
    return api.get('/permissions/menu_tree/')
  },
  
  // 获取子权限列表
  getChildren(id) {
    return api.get(`/permissions/${id}/children/`)
  }
}
