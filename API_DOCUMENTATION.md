# API 接口文档

本文档描述了Vue3核销系统的前端API接口设计和使用方法。

## 目录

- [认证API](#认证api)
- [用户API](#用户api)
- [角色API](#角色api)
- [权限API](#权限api)
- [错误处理](#错误处理)

## 基础配置

### 基础URL
```
开发环境: http://localhost:8000/api/
生产环境: https://your-domain.com/api/
```

### 请求头
```javascript
{
  'Content-Type': 'application/json',
  'Authorization': 'Bearer <access_token>', // 需要认证的接口
  'X-CSRFToken': '<csrf_token>' // POST/PUT/DELETE请求
}
```

### 响应格式

#### 成功响应
```javascript
{
  "status": "success",
  "data": {}, // 响应数据
  "message": "操作成功"
}
```

#### 错误响应
```javascript
{
  "status": "error",
  "error": {
    "code": "ERROR_CODE",
    "message": "错误描述",
    "details": {} // 详细错误信息
  }
}
```

#### 分页响应
```javascript
{
  "count": 100, // 总记录数
  "next": "http://api.example.com/accounts/?page=3", // 下一页URL
  "previous": "http://api.example.com/accounts/?page=1", // 上一页URL
  "results": [] // 当前页数据
}
```

---

## 认证API

### 用户登录

**接口地址:** `POST /auth/login/`

**请求参数:**
```javascript
{
  "username": "user@example.com", // 用户名或邮箱
  "password": "password123" // 密码
}
```

**响应数据:**
```javascript
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "Bearer",
  "expires_in": 3600,
  "user": {
    "id": 1,
    "username": "user@example.com",
    "email": "user@example.com",
    "first_name": "张",
    "last_name": "三",
    "is_active": true,
    "is_staff": false,
    "date_joined": "2024-01-01T00:00:00Z",
    "roles": ["user"],
    "permissions": ["view_profile"]
  }
}
```

**使用示例:**
```javascript
import { authAPI } from '@/api/auth'

try {
  const result = await authAPI.login({
    username: 'user@example.com',
    password: 'password123'
  })
  console.log('登录成功:', result.user)
} catch (error) {
  console.error('登录失败:', error.message)
}
```

### 用户注册

**接口地址:** `POST /auth/register/`

**请求参数:**
```javascript
{
  "username": "newuser@example.com",
  "email": "newuser@example.com",
  "password": "password123",
  "first_name": "李",
  "last_name": "四"
}
```

**响应数据:**
```javascript
{
  "user": {
    "id": 2,
    "username": "newuser@example.com",
    "email": "newuser@example.com",
    "first_name": "李",
    "last_name": "四",
    "is_active": true,
    "date_joined": "2024-01-01T00:00:00Z"
  },
  "message": "注册成功，请查收邮件激活账户"
}
```

### 刷新Token

**接口地址:** `POST /auth/refresh/`

**请求参数:**
```javascript
{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

**响应数据:**
```javascript
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "expires_in": 3600
}
```

### 用户登出

**接口地址:** `POST /auth/logout/`

**请求头:** 需要Authorization

**响应数据:**
```javascript
{
  "message": "登出成功"
}
```

---

## 用户API

### 获取用户列表

**接口地址:** `GET /users/`

**请求参数:**
```javascript
{
  "page": 1, // 页码
  "page_size": 10, // 每页数量
  "search": "张三", // 搜索关键词
  "is_active": true, // 是否激活
  "role": "admin", // 角色筛选
  "ordering": "-date_joined" // 排序字段
}
```

**响应数据:**
```javascript
{
  "count": 50,
  "next": "http://localhost:8000/api/users/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "username": "admin@example.com",
      "email": "admin@example.com",
      "first_name": "管理",
      "last_name": "员",
      "is_active": true,
      "is_staff": true,
      "date_joined": "2024-01-01T00:00:00Z",
      "last_login": "2024-01-15T10:30:00Z",
      "roles": ["admin"],
      "permissions": ["*"]
    }
  ]
}
```

### 获取用户详情

**接口地址:** `GET /users/{id}/`

**响应数据:**
```javascript
{
  "id": 1,
  "username": "admin@example.com",
  "email": "admin@example.com",
  "first_name": "管理",
  "last_name": "员",
  "is_active": true,
  "is_staff": true,
  "date_joined": "2024-01-01T00:00:00Z",
  "last_login": "2024-01-15T10:30:00Z",
  "profile": {
    "avatar": "http://example.com/avatar.jpg",
    "phone": "13800138000",
    "department": "技术部",
    "position": "系统管理员"
  },
  "roles": [
    {
      "id": 1,
      "name": "admin",
      "display_name": "系统管理员"
    }
  ],
  "permissions": ["*"]
}
```

### 创建用户

**接口地址:** `POST /users/`

**请求参数:**
```javascript
{
  "username": "newuser@example.com",
  "email": "newuser@example.com",
  "password": "password123",
  "first_name": "新",
  "last_name": "用户",
  "is_active": true,
  "roles": [2], // 角色ID数组
  "profile": {
    "phone": "13800138001",
    "department": "业务部",
    "position": "业务员"
  }
}
```

### 更新用户

**接口地址:** `PUT /users/{id}/` 或 `PATCH /users/{id}/`

**请求参数:**
```javascript
{
  "first_name": "更新的名字",
  "last_name": "更新的姓氏",
  "is_active": false,
  "profile": {
    "phone": "13800138002"
  }
}
```

### 删除用户

**接口地址:** `DELETE /users/{id}/`

**响应数据:**
```javascript
{
  "message": "用户删除成功"
}
```

### 获取当前用户信息

**接口地址:** `GET /users/me/`

**请求头:** 需要Authorization

**响应数据:** 同获取用户详情

### 更新当前用户信息

**接口地址:** `PUT /users/me/` 或 `PATCH /users/me/`

**请求头:** 需要Authorization

### 修改密码

**接口地址:** `POST /users/change-password/`

**请求参数:**
```javascript
{
  "old_password": "oldpassword123",
  "new_password": "newpassword123"
}
```

---

## 角色API

### 获取角色列表

**接口地址:** `GET /roles/`

**请求参数:**
```javascript
{
  "page": 1,
  "page_size": 10,
  "search": "管理员",
  "ordering": "name"
}
```

**响应数据:**
```javascript
{
  "count": 5,
  "results": [
    {
      "id": 1,
      "name": "admin",
      "display_name": "系统管理员",
      "description": "拥有系统所有权限",
      "is_active": true,
      "created_at": "2024-01-01T00:00:00Z",
      "permissions": [
        {
          "id": 1,
          "name": "add_user",
          "display_name": "添加用户",
          "content_type": "user"
        }
      ],
      "user_count": 2 // 拥有此角色的用户数量
    }
  ]
}
```

### 创建角色

**接口地址:** `POST /roles/`

**请求参数:**
```javascript
{
  "name": "editor",
  "display_name": "编辑员",
  "description": "内容编辑权限",
  "permissions": [1, 2, 3] // 权限ID数组
}
```

### 更新角色

**接口地址:** `PUT /roles/{id}/` 或 `PATCH /roles/{id}/`

### 删除角色

**接口地址:** `DELETE /roles/{id}/`

---

## 权限API

### 获取权限列表

**接口地址:** `GET /permissions/`

**请求参数:**
```javascript
{
  "page": 1,
  "page_size": 20,
  "search": "用户",
  "content_type": "user", // 内容类型筛选
  "ordering": "content_type,name"
}
```

**响应数据:**
```javascript
{
  "count": 50,
  "results": [
    {
      "id": 1,
      "name": "add_user",
      "display_name": "添加用户",
      "content_type": "user",
      "codename": "add_user",
      "description": "允许添加新用户"
    },
    {
      "id": 2,
      "name": "change_user",
      "display_name": "修改用户",
      "content_type": "user",
      "codename": "change_user",
      "description": "允许修改用户信息"
    }
  ]
}
```

### 获取权限分组

**接口地址:** `GET /permissions/groups/`

**响应数据:**
```javascript
{
  "user": {
    "display_name": "用户管理",
    "permissions": [
      {
        "id": 1,
        "name": "add_user",
        "display_name": "添加用户"
      }
    ]
  },
  "role": {
    "display_name": "角色管理",
    "permissions": [
      {
        "id": 5,
        "name": "add_role",
        "display_name": "添加角色"
      }
    ]
  }
}
```

---

## 错误处理

### 错误码说明

| 状态码 | 错误码 | 说明 |
|--------|--------|------|
| 400 | VALIDATION_ERROR | 请求参数验证失败 |
| 401 | UNAUTHORIZED | 未授权，需要登录 |
| 403 | PERMISSION_DENIED | 权限不足 |
| 404 | NOT_FOUND | 资源不存在 |
| 409 | CONFLICT | 资源冲突 |
| 422 | UNPROCESSABLE_ENTITY | 数据格式错误 |
| 429 | RATE_LIMIT_EXCEEDED | 请求频率超限 |
| 500 | INTERNAL_ERROR | 服务器内部错误 |

### 错误处理示例

```javascript
import { userAPI } from '@/api/user'
import { message } from 'ant-design-vue'

try {
  const users = await userAPI.getUsers()
} catch (error) {
  switch (error.response?.status) {
    case 401:
      message.error('登录已过期，请重新登录')
      // 跳转到登录页
      break
    case 403:
      message.error('权限不足，无法访问')
      break
    case 404:
      message.error('请求的资源不存在')
      break
    case 422:
      message.error('数据格式错误')
      break
    case 500:
      message.error('服务器错误，请稍后重试')
      break
    default:
      message.error(error.message || '请求失败')
  }
}
```

---

## 最佳实践

### 1. 错误处理

```javascript
// 使用统一的错误处理
import { useApi } from '@/composables/useApi'

const { executeApi } = useApi()

const loadUsers = async () => {
  await executeApi('getUsers', () => userAPI.getUsers(), {
    showLoading: true,
    showError: true,
    retry: 1
  })
}
```

### 2. 缓存管理

```javascript
// 使用缓存减少重复请求
const loadUserProfile = async () => {
  await executeApi('getUserProfile', () => userAPI.getCurrentUser(), {
    cache: true,
    cacheTime: 5 * 60 * 1000 // 5分钟缓存
  })
}
```

### 3. 请求取消

```javascript
// 组件卸载时取消请求
import { onUnmounted } from 'vue'

const controller = new AbortController()

const loadData = async () => {
  try {
    const result = await userAPI.getUsers({
      signal: controller.signal
    })
  } catch (error) {
    if (error.name === 'AbortError') {
      console.log('请求已取消')
    }
  }
}

onUnmounted(() => {
  controller.abort()
})
```

### 4. 分页处理

```javascript
// 使用列表API组合式函数
import { useListApi } from '@/composables/useApi'

const {
  data: users,
  loading,
  pagination,
  handlePageChange,
  handleSearch,
  refresh
} = useListApi(
  (params) => userAPI.getUsers(params),
  {
    pageSize: 10,
    autoLoad: true
  }
)
```

---

## 更新日志

### v1.0.0 (2024-01-15)
- 初始版本
- 实现基础认证API
- 实现用户管理API
- 实现角色权限API
- 完善错误处理机制

---

## 联系方式

如有问题或建议，请联系开发团队：
- 邮箱: dev@example.com
- 文档更新: 请提交PR到项目仓库