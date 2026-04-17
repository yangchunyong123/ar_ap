# Django 核销系统 API 接口文档

## 项目概述

基于 Django 4.2.7 + Django REST Framework 3.14.0 构建的核销系统后端 API，为 Vue 前端提供完整的数据服务。系统实现了完整的财务核销管理功能，包括客户管理、合同管理、收款管理、核销管理、应收账款管理等核心业务模块。

## 基础信息

- **基础URL**: `http://127.0.0.1:8000/api`
- **认证方式**: JWT Token 认证
- **数据格式**: JSON
- **字符编码**: UTF-8
- **API文档地址**: 
  - Swagger UI: `http://127.0.0.1:8000/api/docs/`
  - ReDoc: `http://127.0.0.1:8000/api/redoc/`
  - OpenAPI Schema: `http://127.0.0.1:8000/api/schema/`

## 技术架构

### 核心技术栈
- **后端框架**: Django 4.2.7
- **API框架**: Django REST Framework 3.14.0
- **认证系统**: djangorestframework-simplejwt 5.3.0
- **API文档**: drf-spectacular 0.26.5
- **跨域处理**: django-cors-headers 4.3.1
- **数据过滤**: django-filter 23.3
- **数据库**: MySQL (主库) / Oracle / SQL Server (外部数据源)
- **缓存**: Redis 5.0.1
- **异步任务**: Celery 5.3.4

### 项目架构特点
- 统一的 API 响应格式
- JWT 认证机制
- 分页和过滤支持
- 自动化文档生成
- 多数据源连接（Oracle NCC、SQL Server OA）
- 事务性操作保证
- 支持批量核销和反核销
- 应收账款自动计算

## 认证机制

### JWT Token 认证
所有需要认证的接口都需要在请求头中包含：
```
Authorization: Bearer <access_token>
```

### Token 获取
通过登录接口获取 access_token 和 refresh_token：
```bash
POST /api/auth/login/
{
  "username": "用户名或邮箱",
  "password": "密码"
}
```

## 统一响应格式

所有API响应均采用统一格式：

### 成功响应
```json
{
  "code": 200,
  "message": "操作成功",
  "data": {},
  "timestamp": "2024-01-01T10:00:00Z"
}
```

### 错误响应
```json
{
  "code": 400,
  "message": "错误信息",
  "data": null,
  "errors": {},
  "timestamp": "2024-01-01T10:00:00Z"
}
```

## API 接口详细说明

# 1. 认证模块 (/api/auth/)

## 1.1 用户登录
- **URL**: `POST /api/auth/login/`
- **功能**: 用户登录认证，支持用户名或邮箱登录
- **权限**: 无需认证

**请求体**:
```json
{
  "username": "admin@example.com",
  "password": "123456"
}
```

**成功响应**:
```
{
  "code": 200,
  "message": "登录成功",
  "data": {
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "user": {
      "id": 1,
      "username": "admin",
      "email": "admin@example.com",
      "first_name": "管理员",
      "roles": ["超级管理员"]
    },
    "expires_in": 86400
  }
}
```

## 1.2 用户登出
- **URL**: `POST /api/auth/logout/`
- **功能**: 用户登出，将 refresh_token 加入黑名单
- **权限**: 需要认证

**请求体**:
```json
{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

## 1.3 用户注册
- **URL**: `POST /api/auth/register/`
- **功能**: 新用户注册
- **权限**: 无需认证

**请求体**:
```json
{
  "username": "newuser",
  "email": "newuser@example.com",
  "password": "password123",
  "first_name": "新用户",
  "last_name": ""
}
```

## 1.4 获取用户信息
- **URL**: `GET /api/auth/user-info/`
- **功能**: 获取当前登录用户信息
- **权限**: 需要认证

**响应示例**:
```json
{
  "code": 200,
  "data": {
    "id": 1,
    "username": "admin",
    "email": "admin@example.com",
    "first_name": "管理员",
    "roles": ["超级管理员"],
    "permissions": ["用户管理", "核销管理"]
  }
}
```

## 1.5 修改密码
- **URL**: `POST /api/auth/change-password/`
- **功能**: 修改当前用户密码
- **权限**: 需要认证

**请求体**:
```json
{
  "old_password": "oldpassword123",
  "new_password": "newpassword123"
}
```

## 1.6 刷新令牌
- **URL**: `POST /api/auth/refresh-token/`
- **功能**: 使用 refresh_token 刷新 access_token
- **权限**: 无需认证

**请求体**:
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

# 2. 用户管理模块 (/api/users/)

## 2.1 用户列表
- **URL**: `GET /api/users/`
- **功能**: 获取系统用户列表，支持分页和搜索
- **权限**: 需要认证

**查询参数**:
- `search`: 搜索关键词（用户名、邮箱、用户ID）
- `page`: 页码（默认为1）
- `page_size`: 每页数量（默认为20）
- `is_active`: 用户状态过滤（true/false）
- `ordering`: 排序方式（created_at、last_login、username）

**响应示例**:
```json
{
  "code": 200,
  "data": {
    "count": 25,
    "next": "http://127.0.0.1:8000/api/users/?page=2",
    "previous": null,
    "results": [
      {
        "id": 1,
        "username": "admin",
        "email": "admin@example.com",
        "first_name": "管理员",
        "last_name": "",
        "user_id": "ADMIN001",
        "is_active": true,
        "created_at": "2024-01-01T10:00:00Z",
        "last_login": "2024-01-20T15:30:00Z",
        "roles": [
          {
            "id": 1,
            "name": "超级管理员",
            "code": "super_admin"
          }
        ]
      }
    ]
  }
}
```

## 2.2 创建用户
- **URL**: `POST /api/users/`
- **功能**: 创建新用户
- **权限**: 需要认证和用户创建权限

**请求体**:
```json
{
  "username": "newuser",
  "email": "newuser@example.com",
  "password": "password123",
  "first_name": "新用户",
  "user_id": "USER001",
  "role_ids": [2, 3]
}
```

## 2.3 用户详情
- **URL**: `GET /api/users/{id}/`
- **功能**: 获取指定用户详细信息
- **权限**: 需要认证

## 2.4 更新用户
- **URL**: `PUT /api/users/{id}/` 或 `PATCH /api/users/{id}/`
- **功能**: 更新用户信息
- **权限**: 需要认证和用户编辑权限

## 2.5 切换用户状态
- **URL**: `PATCH /api/users/{id}/toggle_status/`
- **功能**: 切换用户的激活状态
- **权限**: 需要认证和用户管理权限

# 3. 角色管理模块 (/api/roles/)

## 3.1 角色列表
- **URL**: `GET /api/roles/`
- **功能**: 获取角色列表
- **权限**: 需要认证

**查询参数**:
- `search`: 搜索关键词（角色名称、编码、描述）
- `is_active`: 角色状态过滤
- `ordering`: 排序方式

## 3.2 创建角色
- **URL**: `POST /api/roles/`
- **功能**: 创建新角色
- **权限**: 需要认证和角色创建权限

**请求体**:
```json
{
  "name": "财务管理员",
  "code": "finance_manager",
  "description": "财务模块管理员",
  "permission_ids": [1, 2, 3, 4]
}
```

# 4. 权限管理模块 (/api/permissions/)

## 4.1 权限列表
- **URL**: `GET /api/permissions/`
- **功能**: 获取权限列表
- **权限**: 需要认证

## 4.2 权限树结构
- **URL**: `GET /api/permissions/tree/`
- **功能**: 获取权限的树结构，用于前端菜单渲染
- **权限**: 需要认证

# 5. 财务模块 (/api/finance/)

## 5.1 用户管理 (/api/finance/users/)

### 5.1.1 获取用户列表
- **URL**: `GET /api/finance/users/`
- **功能**: 获取财务系统用户列表
- **权限**: 需要认证

**查询参数**:
- `search`: 搜索关键词（用户名、部门）
- `status`: 用户状态过滤
- `department`: 部门过滤

## 5.2 客户管理 (/api/finance/customers/)

### 5.2.1 获取客户列表
- **URL**: `GET /api/finance/customers/`
- **功能**: 获取客户列表，支持分页和搜索
- **权限**: 需要认证

**查询参数**:
- `search`: 搜索关键词（客户名称、编码、联系人）
- `name`: 客户名称过滤
- `code`: 客户编码过滤
- `page`: 页码
- `page_size`: 每页数量

**响应示例**:
```json
{
  "count": 150,
  "next": "http://127.0.0.1:8000/api/finance/customers/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "示例客户有限公司",
      "code": "CUST001",
      "contact": "张三",
      "phone": "13800138000",
      "address": "北京市朝阳区示例街道123号",
      "created_at": "2024-01-01T10:00:00Z",
      "updated_at": "2024-01-01T10:00:00Z"
    }
  ]
}
```

### 5.2.2 创建客户
- **URL**: `POST /api/finance/customers/`
- **功能**: 创建新客户
- **权限**: 需要认证

**请求体**:
```json
{
  "name": "新客户有限公司",
  "code": "CUST002",
  "contact": "李四",
  "phone": "13900139000",
  "address": "上海市浦东新区示例路456号"
}
```

### 5.2.3 更新客户
- **URL**: `PUT /api/finance/customers/{id}/` 或 `PATCH /api/finance/customers/{id}/`
- **功能**: 更新客户信息
- **权限**: 需要认证

### 5.2.4 删除客户
- **URL**: `DELETE /api/finance/customers/{id}/`
- **功能**: 删除客户
- **权限**: 需要认证

## 5.3 合同管理 (/api/finance/contracts/)

### 5.3.1 获取合同列表
- **URL**: `GET /api/finance/contracts/`
- **功能**: 获取销售合同列表（从外部系统同步）
- **权限**: 需要认证

**查询参数**:
- `customer_name`: 客户名称过滤

### 5.3.2 获取合同详情
- **URL**: `GET /api/finance/contracts/{contract_no}/`
- **功能**: 获取指定合同详细信息
- **权限**: 需要认证

**响应示例**:
```json
{
  "status": 200,
  "message": "Success",
  "data": {
    "contractNo": "HT2024001",
    "contractName": "示例客户有限公司",
    "totalAmount": 1000000.00,
    "prepaymentRate": 30,
    "materialRate": 20,
    "status": "0",
    "receivedAmount": 300000.00,
    "qyrq": "2024-01-01"
  }
}
```

### 5.3.3 获取合同发货批次
- **URL**: `GET /api/finance/contracts/{contract_no}/deliveries/`
- **功能**: 获取指定合同的发货批次信息
- **权限**: 需要认证

**响应示例**:
```json
{
  "status": 200,
  "message": "Success",
  "data": [
    {
      "id": "SO2024001",
      "batchNo": "BATCH001",
      "deliveryDate": "2024-01-15T10:00:00Z",
      "quantity": 100.0,
      "batchAmount": 250000.00,
      "verifiedAmount": 0,
      "verifiedPrepayment": 0,
      "verifiedMaterial": 0,
      "headzj": "HEAD001",
      "bobyzj": "BODY001"
    }
  ]
}
```

**响应示例**:
```json
{
  "code": 200,
  "message": "登录成功",
  "data": {
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "user": {
      "id": 1,
      "username": "admin",
      "email": "admin@example.com",
      "roles": ["超级管理员"],
      "permissions": [...]
    },
    "expires_in": 86400
  }
}
```

### 1.2 用户登出
- **URL**: `POST /api/auth/logout/`
- **功能**: 用户登出，令牌加入黑名单
- **权限**: 需要认证

**请求体**:
```json
{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### 1.3 用户注册
- **URL**: `POST /api/auth/register/`
- **功能**: 新用户注册
- **权限**: 无需认证

**请求体**:
```json
{
  "username": "newuser",
  "email": "newuser@example.com",
  "password": "securepassword",
  "password_confirm": "securepassword"
}
```

### 1.4 获取用户信息
- **URL**: `GET /api/auth/user-info/`
- **功能**: 获取当前登录用户信息
- **权限**: 需要认证

### 1.5 修改密码
- **URL**: `POST /api/auth/change-password/`
- **功能**: 修改当前用户密码
- **权限**: 需要认证

**请求体**:
```json
{
  "old_password": "oldpassword",
  "new_password": "newpassword"
}
```

### 1.6 刷新令牌
- **URL**: `POST /api/auth/refresh-token/`
- **功能**: 使用refresh_token获取新的access_token
- **权限**: 无需认证

**请求体**:
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

## 2. 用户管理模块 (/api/users/)

### 2.1 用户列表
- **URL**: `GET /api/users/`
- **功能**: 获取用户列表，支持分页和过滤
- **权限**: 需要认证

**查询参数**:
- `page`: 页码 (默认: 1)
- `page_size`: 每页数量 (默认: 20)
- `search`: 搜索关键词 (用户名、邮箱、用户ID)
- `status`: 用户状态过滤
- `role`: 角色过滤
- `ordering`: 排序字段

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "count": 100,
    "next": "http://127.0.0.1:8000/api/users/?page=2",
    "previous": null,
    "results": [
      {
        "id": 1,
        "username": "admin",
        "email": "admin@example.com",
        "status": "active",
        "roles": ["超级管理员"],
        "created_at": "2024-01-01T10:00:00Z"
      }
    ]
  }
}
```

### 2.2 创建用户
- **URL**: `POST /api/users/`
- **功能**: 创建新用户
- **权限**: 需要认证

### 2.3 用户详情
- **URL**: `GET /api/users/{id}/`
- **功能**: 获取指定用户详细信息
- **权限**: 需要认证

### 2.4 更新用户
- **URL**: `PUT /api/users/{id}/`
- **功能**: 更新用户信息
- **权限**: 需要认证

### 2.5 删除用户
- **URL**: `DELETE /api/users/{id}/`
- **功能**: 删除用户（软删除）
- **权限**: 需要认证

### 2.6 切换用户状态
- **URL**: `PATCH /api/users/{id}/toggle_status/`
- **功能**: 启用/禁用用户账户
- **权限**: 需要认证

### 2.7 获取个人信息
- **URL**: `GET /api/users/profile/`
- **功能**: 获取当前用户的个人信息
- **权限**: 需要认证

### 2.8 更新个人信息
- **URL**: `PATCH /api/users/update_profile/`
- **功能**: 更新当前用户的个人信息
- **权限**: 需要认证

### 2.9 修改用户密码
- **URL**: `PATCH /api/users/{id}/change_password/`
- **功能**: 修改指定用户的密码
- **权限**: 需要认证

## 3. 角色管理模块 (/api/roles/)

### 3.1 角色列表
- **URL**: `GET /api/roles/`
- **功能**: 获取角色列表
- **权限**: 需要认证

### 3.2 创建角色
- **URL**: `POST /api/roles/`
- **功能**: 创建新角色
- **权限**: 需要认证

### 3.3 角色详情
- **URL**: `GET /api/roles/{id}/`
- **功能**: 获取角色详细信息
- **权限**: 需要认证

### 3.4 更新角色
- **URL**: `PUT /api/roles/{id}/`
- **功能**: 更新角色信息
- **权限**: 需要认证

### 3.5 删除角色
- **URL**: `DELETE /api/roles/{id}/`
- **功能**: 删除角色
- **权限**: 需要认证

### 3.6 切换角色状态
- **URL**: `PATCH /api/roles/{id}/toggle_status/`
- **功能**: 启用/禁用角色
- **权限**: 需要认证

### 3.7 为角色分配用户
- **URL**: `POST /api/roles/{id}/assign_users/`
- **功能**: 为角色分配用户
- **权限**: 需要认证

### 3.8 移除角色下的用户
- **URL**: `DELETE /api/roles/{id}/remove_users/`
- **功能**: 移除角色下的用户
- **权限**: 需要认证

## 4. 权限管理模块 (/api/permissions/)

### 4.1 权限列表
- **URL**: `GET /api/permissions/`
- **功能**: 获取权限列表
- **权限**: 需要认证

### 4.2 创建权限
- **URL**: `POST /api/permissions/`
- **功能**: 创建新权限
- **权限**: 需要认证

### 4.3 权限详情
- **URL**: `GET /api/permissions/{id}/`
- **功能**: 获取权限详细信息
- **权限**: 需要认证

### 4.4 更新权限
- **URL**: `PUT /api/permissions/{id}/`
- **功能**: 更新权限信息
- **权限**: 需要认证

### 4.5 删除权限
- **URL**: `DELETE /api/permissions/{id}/`
- **功能**: 删除权限
- **权限**: 需要认证

### 4.6 切换权限状态
- **URL**: `PATCH /api/permissions/{id}/toggle_status/`
- **功能**: 启用/禁用权限
- **权限**: 需要认证

### 4.7 获取权限树形结构
- **URL**: `GET /api/permissions/tree/`
- **功能**: 获取完整的权限树形结构
- **权限**: 需要认证

### 4.8 获取菜单权限树
- **URL**: `GET /api/permissions/menu_tree/`
- **功能**: 获取菜单类型的权限树
- **权限**: 需要认证

### 4.9 获取子权限列表
- **URL**: `GET /api/permissions/{id}/children/`
- **功能**: 获取指定权限的子权限列表
- **权限**: 需要认证

## 5. 财务核销模块 (/api/finance/)

### 5.1 用户管理
- **URL**: `GET|POST|PUT|DELETE /api/finance/users/`
- **功能**: 财务模块用户管理
- **权限**: 需要认证

### 5.2 客户管理
- **URL**: `GET|POST|PUT|DELETE /api/finance/customers/`
- **功能**: 客户信息管理
- **权限**: 需要认证

**客户模型字段**:
```json
{
  "id": 1,
  "name": "客户名称",
  "code": "客户编码",
  "contact": "联系人",
  "phone": "联系电话",
  "address": "地址",
  "created_at": "创建时间",
  "updated_at": "更新时间"
}
```

### 5.3 合同管理

#### 5.3.1 获取合同列表
- **URL**: `GET /api/finance/contracts/`
- **功能**: 获取销售合同列表（外部数据源）
- **权限**: 需要认证

**查询参数**:
- `customer_name`: 客户名称过滤

**响应示例**:
```json
{
  "status": "success",
  "results": [
    {
      "id": 1,
      "htmc": "项目合同名称",
      "htbh": "HT2024001",
      "htjehs": "1000000.00"
    }
  ],
  "count": 1
}
```

#### 5.3.2 获取合同详情
- **URL**: `GET /api/finance/contracts/{contract_id}/`
- **功能**: 获取指定合同详细信息
- **权限**: 需要认证

#### 5.3.3 获取合同发货批次
- **URL**: `GET /api/finance/contracts/{contract_id}/deliveries/`
- **功能**: 获取合同的发货批次列表
- **权限**: 需要认证

### 5.4 订单管理
- **URL**: `GET|POST|PUT|DELETE /api/finance/orders/`
- **功能**: 销售订单管理
- **权限**: 需要认证

### 5.5 收款管理
- **URL**: `GET|POST|PUT|DELETE /api/finance/payments/`
- **功能**: 销售收款记录管理
- **权限**: 需要认证

**收款模型字段**:
```json
{
  "id": 1,
  "customer": 1,
  "payment_date": "2024-01-20",
  "amount": "300000.00",
  "type": "prepayment",
  "status": "pending",
  "contract": 1,
  "order": null
}
```

**收款类型**:
- `prepayment`: 预付款
- `material`: 备料款
- `arrival`: 到货款
- `acceptance`: 验收款
- `warranty`: 质保款

**收款状态**:
- `pending`: 待核销
- `partial`: 部分核销
- `completed`: 已核销
- `cancelled`: 已取消

#### 5.5.1 获取收款核销状态
- **URL**: `GET /api/finance/payments/{id}/writeoff_status/`
- **功能**: 获取指定收款记录的核销状态
- **权限**: 需要认证

**响应示例**:
```
{
  "payment_amount": "300000.00",
  "total_writeoff": "150000.00",
  "remaining_amount": "150000.00"
}
```

### 5.6 核销记录管理
- **URL**: `GET|POST|PUT|DELETE /api/finance/verifications/`
- **功能**: 核销记录管理
- **权限**: 需要认证

**核销记录模型字段**:
```json
{
  "id": 1,
  "writeoff_no": "HX20240125001",
  "writeoff_date": "2024-01-25",
  "operator": 1,
  "type": "writeoff",
  "status": "confirmed",
  "amount": "150000.00",
  "contract_no": "HT2024001",
  "customer_name": "客户名称",
  "payment_id": 1,
  "remark": "备注信息"
}
```

**核销类型**:
- `writeoff`: 核销
- `reverse`: 反核销

**核销状态**:
- `draft`: 草稿
- `confirmed`: 已确认
- `cancelled`: 已取消

#### 5.6.1 反核销操作
- **URL**: `POST /api/finance/verifications/{id}/reverse/`
- **功能**: 撤销已确认的核销记录
- **权限**: 需要认证

**请求体**:
```json
{
  "operator_id": 1
}
```

#### 5.6.2 自动核销
- **URL**: `POST /api/finance/verifications/auto_writeoff/`
- **功能**: 根据收款类型自动匹配可核销单据
- **权限**: 需要认证

**请求体**:
```json
{
  "payment_id": 1,
  "operator_id": 1,
  "writeoff_date": "2024-01-25"
}
```

### 5.7 核销明细管理
- **URL**: `GET|POST|PUT|DELETE /api/finance/verification-items/`
- **功能**: 核销明细记录管理
- **权限**: 需要认证

### 5.8 应收账款管理
- **URL**: `GET /api/finance/receivables/`
- **功能**: 应收账款管理
- **权限**: 需要认证

#### 5.8.1 应收账款统计
- **URL**: `GET /api/finance/receivables/stats/`
- **功能**: 获取应收账款统计信息
- **权限**: 需要认证

### 5.9 客户付款比例配置
- **URL**: `GET|POST|PUT|DELETE /api/finance/customer-payment-ratios/`
- **功能**: 客户付款比例配置管理
- **权限**: 需要认证

**配置模型字段**:
```json
{
  "id": 1,
  "customer_name": "客户名称",
  "contract_no": "合同编号",
  "prepayment_ratio": "10.00",
  "material_ratio": "20.00",
  "arrival_ratio": "30.00",
  "acceptance_ratio": "30.00",
  "warranty_ratio": "10.00",
  "is_active": true,
  "is_default": false
}
```

#### 5.9.1 获取客户配置
- **URL**: `GET /api/finance/customer-payment-ratios/get_customer_ratios/`
- **功能**: 智能获取客户的付款比例配置
- **权限**: 需要认证

**查询参数**:
- `customer_name`: 客户名称 (必需)
- `contract_no`: 合同编号 (可选)

### 5.10 发货管理
- **URL**: `POST /api/finance/zsgcdeliveries/`
- **功能**: 创建发货记录（核销时自动调用）
- **权限**: 需要认证

## 客户付款比例配置完整接口说明

## 5.10 客户付款比例配置管理 (/api/finance/customer-payment-ratios/)

### 5.10.1 获取配置列表
- **URL**: `GET /api/finance/customer-payment-ratios/`
- **功能**: 获取客户付款比例配置列表
- **权限**: 需要认证

**查询参数**:
- `search`: 搜索关键词（客户名称、合同编号）
- `customer_name`: 客户名称过滤
- `contract_no`: 合同编号过滤
- `is_active`: 是否激活过滤
- `is_default`: 是否默认配置过滤
- `page`: 页码
- `page_size`: 每页数量

### 5.10.2 创建付款比例配置
- **URL**: `POST /api/finance/customer-payment-ratios/`
- **功能**: 创建新的客户付款比例配置，支持重复配置检查和默认配置管理
- **权限**: 需要认证

**请求体**:
```json
{
  "customer_name": "示例客户有限公司",
  "contract_no": "HT2024001",
  "prepayment_ratio": 30.00,
  "material_ratio": 20.00,
  "arrival_ratio": 30.00,
  "acceptance_ratio": 15.00,
  "warranty_ratio": 5.00,
  "is_active": true,
  "is_default": false,
  "remark": "特殊客户配置"
}
```

**响应示例**:
```json
{
  "id": 1,
  "customer_name": "示例客户有限公司",
  "contract_no": "HT2024001",
  "prepayment_ratio": "30.00",
  "material_ratio": "20.00",
  "arrival_ratio": "30.00",
  "acceptance_ratio": "15.00",
  "warranty_ratio": "5.00",
  "is_active": true,
  "is_default": false,
  "created_by": "admin",
  "remark": "特殊客户配置",
  "message": "客户付款比例配置创建成功",
  "config_type": "contract_specific",
  "total_ratio": 100.0,
  "config_type_display": "合同专用配置",
  "status_display": "已启用"
}
```

### 5.10.3 更新付款比例配置
- **URL**: `PUT /api/finance/customer-payment-ratios/{id}/` 或 `PATCH /api/finance/customer-payment-ratios/{id}/`
- **功能**: 更新客户付款比例配置，支持部分更新和默认配置管理
- **权限**: 需要认证

**请求体** (部分更新示例):
```json
{
  "prepayment_ratio": 35.00,
  "material_ratio": 25.00,
  "arrival_ratio": 25.00,
  "acceptance_ratio": 10.00,
  "warranty_ratio": 5.00,
  "remark": "调整后的配置"
}
```

### 5.10.4 删除付款比例配置
- **URL**: `DELETE /api/finance/customer-payment-ratios/{id}/`
- **功能**: 删除客户付款比例配置，支持软删除和硬删除
- **权限**: 需要认证

**查询参数**:
- `soft_delete`: 是否软删除（true/false，默认false）

**响应示例**:
```json
{
  "message": "客户 示例客户有限公司 的配置已删除",
  "customer_name": "示例客户有限公司",
  "contract_no": "HT2024001",
  "deleted": true
}
```

### 5.10.5 切换配置状态
- **URL**: `PATCH /api/finance/customer-payment-ratios/{id}/toggle_status/`
- **功能**: 切换配置的激活/禁用状态
- **权限**: 需要认证

**响应示例**:
```json
{
  "message": "配置已启用",
  "customer_name": "示例客户有限公司",
  "contract_no": "HT2024001",
  "is_active": true,
  "updated_at": "2024-01-26T15:30:00Z"
}
```

### 5.10.6 设置为默认配置
- **URL**: `PATCH /api/finance/customer-payment-ratios/{id}/set_as_default/`
- **功能**: 设置指定配置为客户的默认配置，自动取消其他默认配置
- **权限**: 需要认证

**响应示例**:
```json
{
  "message": "已设置为默认配置",
  "customer_name": "示例客户有限公司",
  "contract_no": "默认配置",
  "is_default": true,
  "is_active": true,
  "updated_at": "2024-01-26T15:30:00Z"
}
```

### 5.10.7 批量更新配置
- **URL**: `POST /api/finance/customer-payment-ratios/batch_update/`
- **功能**: 批量更新多个客户付款比例配置
- **权限**: 需要认证

**请求体**:
```json
{
  "configs": [
    {
      "id": 1,
      "prepayment_ratio": 35.00,
      "material_ratio": 25.00,
      "arrival_ratio": 25.00,
      "acceptance_ratio": 10.00,
      "warranty_ratio": 5.00
    },
    {
      "id": 2,
      "is_active": false
    }
  ]
}
```

**响应示例**:
```json
{
  "message": "批量更新完成，成功 2 条，失败 0 条",
  "updated_configs": [
    {
      "id": 1,
      "customer_name": "示例客户有限公司",
      "prepayment_ratio": "35.00"
    }
  ],
  "errors": [],
  "success_count": 2,
  "error_count": 0
}
```

### 5.10.8 复制配置
- **URL**: `POST /api/finance/customer-payment-ratios/copy_config/`
- **功能**: 复制现有配置到新的客户或合同
- **权限**: 需要认证

**请求体**:
```json
{
  "source_id": 1,
  "target_customer_name": "新客户有限公司",
  "target_contract_no": "HT2024002"
}
```

**响应示例**:
```json
{
  "message": "配置复制成功",
  "source_config": {
    "id": 1,
    "customer_name": "示例客户有限公司",
    "contract_no": "HT2024001"
  },
  "new_config": {
    "id": 3,
    "customer_name": "新客户有限公司",
    "contract_no": "HT2024002",
    "prepayment_ratio": "30.00",
    "material_ratio": "20.00",
    "arrival_ratio": "30.00",
    "acceptance_ratio": "15.00",
    "warranty_ratio": "5.00",
    "is_active": true,
    "is_default": false,
    "remark": "从 示例客户有限公司 复制的配置"
  }
}
```

### 5.10.9 智能获取客户配置
- **URL**: `GET /api/finance/customer-payment-ratios/get_customer_ratios/`
- **功能**: 智能获取客户的付款比例配置，支持配置优先级和回退逻辑
- **权限**: 需要认证

**查询参数**:
- `customer_name`: 客户名称（必填）
- `contract_no`: 合同编号（可选）

**配置查找优先级**:
1. 客户+合同特定配置
2. 客户默认配置
3. 客户任意配置
4. 系统默认配置

**响应示例**（配置存在但未启用）:
```json
{
  "status": "inactive",
  "message": "客户配置存在但未启用",
  "config_exists": true,
  "is_active": false,
  "customer_name": "禾润(天津）智能科技有限公司"
}
```

**响应示例**（配置正常）:
```json
{
  "id": 1,
  "customer_name": "示例客户有限公司",
  "prepayment_ratio": "30.00",
  "material_ratio": "20.00",
  "arrival_ratio": "30.00",
  "acceptance_ratio": "15.00",
  "warranty_ratio": "5.00",
  "status": "active",
  "message": "已配置激活",
  "config_exists": true,
  "is_active": true,
  "config_type": "customer_config"
}
```

## 数据验证规则

### 1. 比例验证
- 所有付款比例之和必须等于100%
- 每个比例值必须在0-100之间
- 支持小数点后两位精度

### 2. 唯一性验证
- 同一客户的同一合同只能有一个配置
- 系统默认配置只能有一个
- 每个客户只能有一个默认配置

### 3. 字段验证
- 客户名称：必填，长度不超过200字符
- 合同编号：可选，长度不超过100字符
- 备注：可选，长度不超过500字符

### 4. 业务规则
- 系统默认配置不能删除
- 设置默认配置时自动激活
- 软删除时设置为非激活状态

## 错误码说明

| 错误码 | 说明 |
|--------|------|
| 200 | 请求成功 |
| 201 | 创建成功 |
| 400 | 请求参数错误 |
| 401 | 未认证或认证失败 |
| 403 | 权限不足 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

## 核心业务流程

### 1. 核销流程
1. 创建收款记录
2. 选择核销类型和关联单据
3. 创建核销记录和明细
4. 系统自动更新收款状态
5. 生成应收账款记录（如需要）

### 2. 反核销流程
1. 选择已确认的核销记录
2. 执行反核销操作
3. 系统恢复相关记录状态
4. 生成反核销记录

### 3. 应收账款管理
1. 基于发货批次和核销记录计算
2. 支持分状态统计和查询
3. 支持逾期提醒和状态跟踪

## 注意事项

1. **认证要求**: 所有接口都需要 JWT Token 认证
2. **数据格式**: 统一使用 JSON 格式，日期格式为 YYYY-MM-DD
3. **金额精度**: 金额字段使用 Decimal 类型，保证计算精度
4. **事务处理**: 核销操作使用数据库事务，确保数据一致性
5. **权限控制**: 基于角色的权限控制系统
6. **分页查询**: 默认每页 20 条记录，支持自定义
7. **搜索功能**: 支持多字段模糊搜索
8. **外部数据**: 部分数据来自 Oracle NCC 和 SQL Server OA 系统
9. **状态管理**: 自动维护收款、核销、应收账款状态
10. **审计日志**: 重要操作自动记录操作人和时间

## 默认账户

| 角色 | 邮箱 | 密码 | 权限 |
|------|------|------|------|
| 超级管理员 | admin@example.com | 123456 | 所有权限 |
| 管理员 | manager@example.com | 123456 | 除删除外的所有权限 |
| 普通用户 | user@example.com | 123456 | 仅查看权限 |

---

**文档版本**: v2.1  
**更新日期**: 2024-01-26  
**维护人**: 开发团队  
**技术支持**: 核销系统开发组

> 本文档基于当前项目代码自动生成，如有疑问请联系开发团队或查看在线 API 文档。