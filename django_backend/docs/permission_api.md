# 权限管理系统 API 接口文档

## 概述

本文档描述了应收系统权限管理模块的所有API接口，包括用户管理、角色管理、权限管理等功能。系统采用基于角色的访问控制（RBAC）机制。

**基础信息:**
- 基础URL: `/api/v1/`
- 认证方式: JWT Token
- 内容类型: `application/json`
- 字符编码: `UTF-8`

## 通用响应格式

### 成功响应
```json
{
  "code": 200,
  "message": "成功",
  "data": {
    // 具体数据
  }
}
```

### 分页响应
```json
{
  "code": 200,
  "message": "成功",
  "data": {
    "results": [...],
    "pagination": {
      "count": 100,
      "page": 1,
      "page_size": 20,
      "total_pages": 5
    }
  }
}
```

### 错误响应
```json
{
  "code": 400,
  "message": "请求参数错误",
  "data": {
    "field_name": ["错误描述"]
  }
}
```

## 1. 用户管理接口

### 1.1 获取用户列表
- **接口地址**: `GET /users/`
- **接口描述**: 获取用户列表，支持分页和搜索
- **权限要求**: `system:user:view`

**请求参数:**
| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| page | integer | 否 | 页码，默认1 |
| page_size | integer | 否 | 每页数量，默认20 |
| search | string | 否 | 搜索关键字（用户名、邮箱） |
| status | string | 否 | 状态筛选：active/inactive |
| role_id | integer | 否 | 角色ID筛选 |

**响应示例:**
```json
{
  "code": 200,
  "message": "成功",
  "data": {
    "results": [
      {
        "id": 1,
        "username": "admin",
        "email": "admin@example.com",
        "first_name": "管理员",
        "last_name": "",
        "is_active": true,
        "status": "active",
        "roles": [
          {
            "id": 1,
            "name": "超级管理员",
            "code": "SUPER_ADMIN"
          }
        ],
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:00:00Z",
        "last_login": "2024-01-01T12:00:00Z"
      }
    ],
    "pagination": {
      "count": 1,
      "page": 1,
      "page_size": 20,
      "total_pages": 1
    }
  }
}
```

### 1.2 创建用户
- **接口地址**: `POST /users/`
- **接口描述**: 创建新用户
- **权限要求**: `system:user:create`

**请求参数:**
```json
{
  "username": "newuser",
  "email": "newuser@example.com",
  "password": "password123",
  "first_name": "新用户",
  "last_name": "",
  "status": "active",
  "role_ids": [2, 3]
}
```

**字段说明:**
| 字段名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| username | string | 是 | 用户名，2-30字符 |
| email | string | 是 | 邮箱地址 |
| password | string | 是 | 密码，最少8位 |
| first_name | string | 否 | 姓名 |
| last_name | string | 否 | 姓氏 |
| status | string | 否 | 状态：active/inactive，默认active |
| role_ids | array | 否 | 角色ID数组 |

### 1.3 获取用户详情
- **接口地址**: `GET /users/{id}/`
- **接口描述**: 获取指定用户的详细信息
- **权限要求**: `system:user:view`

**响应示例:**
```json
{
  "code": 200,
  "message": "成功",
  "data": {
    "id": 1,
    "username": "admin",
    "email": "admin@example.com",
    "first_name": "管理员",
    "last_name": "",
    "is_active": true,
    "status": "active",
    "roles": [...],
    "permissions": [
      {
        "id": 1,
        "name": "查看用户",
        "code": "system:user:view",
        "module": "系统管理"
      }
    ],
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z",
    "last_login": "2024-01-01T12:00:00Z"
  }
}
```

### 1.4 更新用户
- **接口地址**: `PUT /users/{id}/`
- **接口描述**: 更新用户信息
- **权限要求**: `system:user:edit`

**请求参数:** 同创建用户，password字段可选

### 1.5 删除用户
- **接口地址**: `DELETE /users/{id}/`
- **接口描述**: 删除用户
- **权限要求**: `system:user:delete`

### 1.6 切换用户状态
- **接口地址**: `PATCH /users/{id}/toggle_status/`
- **接口描述**: 启用/禁用用户
- **权限要求**: `system:user:edit`

## 2. 角色管理接口

### 2.1 获取角色列表
- **接口地址**: `GET /roles/`
- **接口描述**: 获取角色列表，支持分页和搜索
- **权限要求**: `system:role:view`

**请求参数:**
| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| page | integer | 否 | 页码，默认1 |
| page_size | integer | 否 | 每页数量，默认20 |
| search | string | 否 | 搜索关键字（角色名称、代码） |
| status | string | 否 | 状态筛选：active/inactive |

**响应示例:**
```json
{
  "code": 200,
  "message": "成功",
  "data": {
    "results": [
      {
        "id": 1,
        "name": "超级管理员",
        "code": "SUPER_ADMIN",
        "description": "系统超级管理员，拥有所有权限",
        "status": "active",
        "user_count": 1,
        "permissions": [
          {
            "id": 1,
            "name": "查看用户",
            "code": "system:user:view"
          }
        ],
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:00:00Z"
      }
    ],
    "pagination": {
      "count": 1,
      "page": 1,
      "page_size": 20,
      "total_pages": 1
    }
  }
}
```

### 2.2 创建角色
- **接口地址**: `POST /roles/`
- **接口描述**: 创建新角色
- **权限要求**: `system:role:create`

**请求参数:**
```json
{
  "name": "财务人员",
  "code": "FINANCE_USER",
  "description": "财务部门工作人员",
  "status": "active",
  "permission_ids": [20, 21, 22, 25, 26, 28, 29]
}
```

**字段说明:**
| 字段名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| name | string | 是 | 角色名称，2-50字符 |
| code | string | 是 | 角色代码，大写字母和下划线 |
| description | string | 否 | 角色描述 |
| status | string | 否 | 状态：active/inactive，默认active |
| permission_ids | array | 否 | 权限ID数组 |

### 2.3 获取角色详情
- **接口地址**: `GET /roles/{id}/`
- **接口描述**: 获取指定角色的详细信息
- **权限要求**: `system:role:view`

### 2.4 更新角色
- **接口地址**: `PUT /roles/{id}/`
- **接口描述**: 更新角色信息
- **权限要求**: `system:role:edit`

### 2.5 删除角色
- **接口地址**: `DELETE /roles/{id}/`
- **接口描述**: 删除角色
- **权限要求**: `system:role:delete`

### 2.6 切换角色状态
- **接口地址**: `PATCH /roles/{id}/toggle_status/`
- **接口描述**: 启用/禁用角色
- **权限要求**: `system:role:edit`

### 2.7 为角色分配用户
- **接口地址**: `POST /roles/{id}/assign_users/`
- **接口描述**: 为角色分配用户
- **权限要求**: `system:role:edit`

**请求参数:**
```json
{
  "user_ids": [1, 2, 3]
}
```

### 2.8 移除角色下的用户
- **接口地址**: `DELETE /roles/{id}/remove_users/`
- **接口描述**: 移除角色下的用户
- **权限要求**: `system:role:edit`

**请求参数:**
```json
{
  "user_ids": [1, 2]
}
```

## 3. 权限管理接口

### 3.1 获取权限列表
- **接口地址**: `GET /permissions/`
- **接口描述**: 获取权限列表，支持分页和搜索
- **权限要求**: `system:permission:view`

**请求参数:**
| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| page | integer | 否 | 页码，默认1 |
| page_size | integer | 否 | 每页数量，默认20 |
| search | string | 否 | 搜索关键字（权限名称、代码） |
| type | string | 否 | 权限类型：menu/button/api |
| status | string | 否 | 状态筛选：active/inactive |
| parent_id | integer | 否 | 父级权限ID |

**响应示例:**
```json
{
  "code": 200,
  "message": "成功",
  "data": {
    "results": [
      {
        "id": 1,
        "name": "系统管理",
        "code": "system",
        "type": "menu",
        "parent_id": null,
        "description": "系统管理模块",
        "status": "active",
        "sort_order": 1,
        "route_path": "/system",
        "icon": "SettingOutlined",
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:00:00Z",
        "children": [
          {
            "id": 2,
            "name": "用户管理",
            "code": "system:user",
            "type": "menu",
            "parent_id": 1,
            "description": "用户管理子模块",
            "status": "active",
            "route_path": "/system/users",
            "children": [...]
          }
        ]
      }
    ],
    "pagination": {
      "count": 50,
      "page": 1,
      "page_size": 20,
      "total_pages": 3
    }
  }
}
```

### 3.2 获取权限树形结构
- **接口地址**: `GET /permissions/tree/`
- **接口描述**: 获取完整的权限树形结构
- **权限要求**: `system:permission:view`

**响应示例:**
```json
{
  "code": 200,
  "message": "成功",
  "data": [
    {
      "id": 1,
      "name": "系统管理",
      "code": "system",
      "type": "menu",
      "children": [
        {
          "id": 2,
          "name": "用户管理",
          "code": "system:user",
          "type": "menu",
          "children": [
            {
              "id": 3,
              "name": "查看用户",
              "code": "system:user:view",
              "type": "button",
              "children": []
            }
          ]
        }
      ]
    },
    {
      "id": 20,
      "name": "资金核销",
      "code": "fund",
      "type": "menu",
      "children": [
        {
          "id": 21,
          "name": "应收账款",
          "code": "fund:receivable",
          "type": "menu",
          "children": [...]
        }
      ]
    },
    {
      "id": 40,
      "name": "项目管理",
      "code": "project",
      "type": "menu",
      "children": [...]
    }
  ]
}
```

### 3.3 创建权限
- **接口地址**: `POST /permissions/`
- **接口描述**: 创建新权限
- **权限要求**: `system:permission:create`

**请求参数:**
```json
{
  "name": "导出数据",
  "code": "fund:receivable:export",
  "type": "button",
  "parent_id": 21,
  "description": "导出应收账款数据",
  "status": "active",
  "sort_order": 10,
  "route_path": null,
  "icon": null
}
```

### 3.4 获取权限详情
- **接口地址**: `GET /permissions/{id}/`
- **接口描述**: 获取指定权限的详细信息
- **权限要求**: `system:permission:view`

### 3.5 更新权限
- **接口地址**: `PUT /permissions/{id}/`
- **接口描述**: 更新权限信息
- **权限要求**: `system:permission:edit`

### 3.6 删除权限
- **接口地址**: `DELETE /permissions/{id}/`
- **接口描述**: 删除权限
- **权限要求**: `system:permission:delete`

### 3.7 获取菜单权限树
- **接口地址**: `GET /permissions/menu_tree/`
- **接口描述**: 获取当前用户可访问的菜单权限树
- **权限要求**: 已登录用户

### 3.8 获取子权限列表
- **接口地址**: `GET /permissions/{id}/children/`
- **接口描述**: 获取指定权限的所有子权限
- **权限要求**: `system:permission:view`

## 4. 认证相关接口

### 4.1 用户登录
- **接口地址**: `POST /auth/login/`
- **接口描述**: 用户登录获取访问令牌

**请求参数:**
```json
{
  "username": "admin",
  "password": "password123"
}
```

**响应示例:**
```json
{
  "code": 200,
  "message": "登录成功",
  "data": {
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGci...",
    "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGci...",
    "expires_in": 3600,
    "user": {
      "id": 1,
      "username": "admin",
      "email": "admin@example.com",
      "roles": [...],
      "permissions": [...]
    }
  }
}
```

### 4.2 刷新令牌
- **接口地址**: `POST /auth/refresh/`
- **接口描述**: 使用刷新令牌获取新的访问令牌

**请求参数:**
```json
{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGci..."
}
```

### 4.3 用户登出
- **接口地址**: `POST /auth/logout/`
- **接口描述**: 用户登出，撤销令牌

### 4.4 获取当前用户信息
- **接口地址**: `GET /auth/me/`
- **接口描述**: 获取当前登录用户的详细信息

## 5. 权限验证中间件

### 5.1 权限检查
所有需要权限的接口都应该在请求头中携带JWT令牌：

```
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGci...
```

### 5.2 权限码说明

#### 系统管理模块
- `system:user:view` - 查看用户
- `system:user:create` - 创建用户
- `system:user:edit` - 编辑用户
- `system:user:delete` - 删除用户
- `system:role:view` - 查看角色
- `system:role:create` - 创建角色
- `system:role:edit` - 编辑角色
- `system:role:delete` - 删除角色
- `system:permission:view` - 查看权限
- `system:permission:create` - 创建权限
- `system:permission:edit` - 编辑权限
- `system:permission:delete` - 删除权限

#### 资金核销模块
- `fund:receivable:view` - 查看应收账款
- `fund:receivable:create` - 新增应收账款
- `fund:receivable:edit` - 编辑应收账款
- `fund:arrival:view` - 查看到款金额
- `fund:arrival:create` - 新增到款金额
- `fund:verification:view` - 查看核销记录
- `fund:verification:create` - 创建核销记录

#### 项目管理模块
- `project:accounting:view` - 查看项目核算
- `project:accounting:create` - 新增项目核算
- `project:sales:view` - 查看销售项目
- `project:sales:create` - 创建项目关系
- `project:purchase:view` - 查看采购项目
- `project:customer:view` - 查看客户汇总

## 6. 错误码说明

| 错误码 | 描述 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未认证/令牌无效 |
| 403 | 权限不足 |
| 404 | 资源不存在 |
| 409 | 资源冲突（如用户名已存在） |
| 422 | 数据验证失败 |
| 500 | 服务器内部错误 |

## 7. 数据模型

### 用户模型 (User)
```python
{
  "id": "用户ID",
  "username": "用户名",
  "email": "邮箱",
  "first_name": "姓名",
  "last_name": "姓氏",
  "is_active": "是否激活",
  "status": "状态",
  "roles": "角色列表",
  "created_at": "创建时间",
  "updated_at": "更新时间",
  "last_login": "最后登录时间"
}
```

### 角色模型 (Role)
```python
{
  "id": "角色ID",
  "name": "角色名称",
  "code": "角色代码",
  "description": "角色描述",
  "status": "状态",
  "permissions": "权限列表",
  "user_count": "用户数量",
  "created_at": "创建时间",
  "updated_at": "更新时间"
}
```

### 权限模型 (Permission)
```python
{
  "id": "权限ID",
  "name": "权限名称",
  "code": "权限代码",
  "type": "权限类型",
  "parent_id": "父级权限ID",
  "description": "权限描述",
  "status": "状态",
  "sort_order": "排序",
  "route_path": "路由路径",
  "icon": "图标",
  "children": "子权限列表",
  "created_at": "创建时间",
  "updated_at": "更新时间"
}
```

## 8. 开发注意事项

1. **安全性**: 所有接口都需要JWT认证，敏感操作需要二次验证
2. **性能**: 权限树查询建议使用缓存，避免频繁数据库查询
3. **一致性**: 权限变更后需要清除相关用户的权限缓存
4. **日志**: 重要操作需要记录操作日志
5. **事务**: 角色权限分配等操作需要使用数据库事务
6. **验证**: 严格验证用户输入，防止SQL注入等安全问题

---

**文档版本**: v1.0
**最后更新**: 2024-01-01
**维护人**: 开发团队