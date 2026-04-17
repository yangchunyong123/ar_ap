import api from './index'

export const usersAPI = {
  // 获取用户列表
  getUsers(params) {
    return api.get('/users/', { params })
  },

  // 创建用户
  createUser(data) {
    return api.post('/users/', data)
  },

  // 获取用户详情
  getUser(id) {
    return api.get(`/users/${id}/`)
  },

  // 更新用户
  updateUser(id, data) {
    return api.put(`/users/${id}/`, data)
  },

  // 部分更新用户
  patchUser(id, data) {
    return api.patch(`/users/${id}/`, data)
  },

  // 删除用户
  deleteUser(id) {
    return api.delete(`/users/${id}/`)
  },

  // 切换用户状态
  toggleUserStatus(id) {
    return api.patch(`/users/${id}/toggle_status/`)
  },

  // 获取个人信息
  getProfile() {
    return api.get('/users/profile/')
  },

  // 更新个人信息
  updateProfile(data) {
    return api.patch('/users/update_profile/', data)
  },

  // 修改用户密码
  changePassword(id, data) {
    return api.patch(`/users/${id}/change_password/`, data)
  },

  // 重置用户密码（仅超级管理员）
  resetPassword(id) {
    return api.patch(`/users/${id}/reset_password/`)
  }
}
