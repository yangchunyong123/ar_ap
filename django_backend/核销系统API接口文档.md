# 财务核销系统 API 接口文档

## 概述

本文档描述了基于Django REST Framework构建的财务核销系统的完整API接口，包括用户管理、客户管理、合同管理、订单管理、发货管理、收款管理、核销记录管理、核销明细管理、应收账款管理、客户付款比例配置等核心功能模块。

## 基础信息

- **基础URL**: `/api/finance/`
- **项目架构**: Django 4.2.7 + Django REST Framework 3.14.0
- **认证方式**: JWT Token认证
- **数据格式**: JSON
- **字符编码**: UTF-8
- **响应格式**: 统一JSON响应结构
- **文档生成**: DRF-Spectacular 0.26.5
- **API文档地址**: 
  - Swagger UI: `/api/docs/`
  - ReDoc: `/api/redoc/`
  - Schema: `/api/schema/`

## 1. 用户管理接口

### 1.1 获取用户列表
- **URL**: `GET /api/finance/users/`
- **功能**: 获取系统用户列表
- **权限**: 需要认证
- **查询参数**:
  - `search`: 搜索关键词（用户名、部门）
  - `status`: 用户状态过滤
  - `department`: 部门过滤
  - `page`: 页码 (integer, default=1)
  - `page_size`: 每页数量 (integer, default=20)

**响应示例**:
```json
{
  "count": 10,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "email": "admin@example.com",
      "user": "admin",
      "status": "active"
    }
  ]
}
```

### 1.2 获取用户详情
- **URL**: `GET /api/finance/users/{id}/`
- **功能**: 获取指定用户详细信息
- **权限**: 需要认证

### 1.3 创建用户
- **URL**: `POST /api/finance/users/`
- **功能**: 创建新用户
- **权限**: 需要认证

### 1.4 更新用户
- **URL**: `PUT /api/finance/users/{id}/`
- **功能**: 更新用户信息
- **权限**: 需要认证

### 1.5 删除用户
- **URL**: `DELETE /api/finance/users/{id}/`
- **功能**: 删除用户
- **权限**: 需要认证

## 2. 客户管理接口

### 2.1 获取客户列表
- **URL**: `GET /api/finance/customers/`
- **功能**: 获取客户列表
- **权限**: 需要认证
- **查询参数**:
  - `search`: 搜索关键词（客户名称、编码、联系人）
  - `code`: 客户编码过滤
  - `page`: 页码 (integer)
  - `page_size`: 每页数量 (integer)

**响应示例**:
```json
{
  "count": 50,
  "next": "http://localhost:8000/api/finance/customers/?page=2",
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

### 2.2 创建客户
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

### 2.3 更新客户
- **URL**: `PUT /api/finance/customers/{id}/`
- **功能**: 更新客户信息
- **权限**: 需要认证

### 2.4 删除客户
- **URL**: `DELETE /api/finance/customers/{id}/`
- **功能**: 删除客户
- **权限**: 需要认证

## 3. 合同管理接口

### 3.1 获取合同列表
- **URL**: `GET /api/finance/contracts/`
- **功能**: 获取销售合同列表（从外部系统同步）
- **权限**: 需要认证
- **查询参数**:
  - `customer_name`: 客户名称过滤

**响应示例**:
```json
{
  "status": "success",
  "results": [
    {
      "id": 1,
      "htmc": "示例项目合同",
      "htbh": "HT2024001",
      "htjehs": "1000000.00"
    }
  ],
  "count": 1
}
```

### 3.2 获取合同详情
- **URL**: `GET /api/finance/contracts/{contract_id}/`
- **功能**: 获取指定合同详细信息
- **权限**: 需要认证

**响应示例**:
```json
{
  "status": 200,
  "message": "Success",
  "data": {
    "contractNo": "HT2024001",
    "contractName": "示例项目合同",
    "totalAmount": "1000000.00",
    "prepaymentRate": 0,
    "materialRate": 0,
    "status": "0",
    "receivedAmount": 0,
    "qyrq": "2024-01-01"
  }
}
```

### 3.3 获取合同发货批次
- **URL**: `GET /api/finance/contracts/{contract_id}/deliveries/`
- **功能**: 获取合同的发货批次列表
- **权限**: 需要认证

**响应示例**:
```json
{
  "status": 200,
  "message": "Success",
  "data": [
    {
      "id": "SO001",
      "batchNo": "BATCH001",
      "deliveryDate": "2024-01-15",
      "quantity": 100.0,
      "batchAmount": 500000.0,
      "verifiedAmount": 0,
      "verifiedPrepayment": 0,
      "verifiedMaterial": 0,
      "headzj": "HEAD001",
      "bobyzj": "BODY001"
    }
  ]
}
```

## 4. 订单管理接口

### 4.1 获取订单列表
- **URL**: `GET /api/finance/orders/`
- **功能**: 获取销售订单列表
- **权限**: 需要认证
- **查询参数**:
  - `search`: 搜索关键词（订单编号、合同编号）
  - `status`: 订单状态过滤
  - `contract`: 合同ID过滤
  - `page`: 页码 (integer)
  - `page_size`: 每页数量 (integer)

**响应示例**:
```json
{
  "count": 30,
  "results": [
    {
      "id": 1,
      "order_no": "SO2024001",
      "contract": 1,
      "order_date": "2024-01-15",
      "order_amount": "500000.00",
      "status": "processing",
      "created_at": "2024-01-15T10:00:00Z",
      "updated_at": "2024-01-15T10:00:00Z"
    }
  ]
}
```

### 4.2 创建订单
- **URL**: `POST /api/finance/orders/`
- **功能**: 创建销售订单
- **权限**: 需要认证

### 4.3 更新订单
- **URL**: `PUT /api/finance/orders/{id}/`
- **功能**: 更新订单信息
- **权限**: 需要认证

### 4.4 删除订单
- **URL**: `DELETE /api/finance/orders/{id}/`
- **功能**: 删除订单
- **权限**: 需要认证

## 5. 发货管理接口

### 5.1 创建发货记录
- **URL**: `POST /api/finance/zsgcdeliveries/`
- **功能**: 创建发货记录（核销时自动调用）
- **权限**: 需要认证

**请求体**:
```json
{
  "htbh": "HT2024001",
  "id": 1,
  "delivery": {
    "deliveryDate": "2024-01-20",
    "batchNo": "BATCH001",
    "batchAmount": 100000.00,
    "quantity": 100,
    "headzj": "HEAD001",
    "bobyzj": "BODY001"
  }
}
```

**响应示例**:
```json
{
  "ret": true,
  "msg": "数据添加成功！"
}
```

## 6. 收款管理接口

### 6.1 获取收款列表
- **URL**: `GET /api/finance/payments/`
- **功能**: 获取收款记录列表
- **权限**: 需要认证
- **查询参数**:
  - `search`: 搜索关键词（收款单号、客户名称）
  - `customer_name`: 客户名称过滤
  - `type`: 收款类型过滤 (`prepayment`, `material`, `arrival`, `acceptance`, `warranty`)
  - `status`: 收款状态过滤 (`pending`, `partial`, `completed`, `cancelled`)
  - `start_date`: 收款日期起始 (YYYY-MM-DD)
  - `end_date`: 收款日期结束 (YYYY-MM-DD)
  - `payment_type`: 付款类型过滤
  - `verify_status`: 核销状态过滤
  - `page`: 页码 (integer, default=1)
  - `page_size`: 每页数量 (integer, default=20)

**响应示例**:
```json
{
  "count": 100,
  "next": "http://localhost:8000/api/finance/payments/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "customer": {
        "id": 1,
        "name": "示例客户有限公司",
        "code": "CUST001"
      },
      "payment_date": "2024-01-20",
      "amount": "300000.00",
      "type": "prepayment",
      "type2": "",
      "status": "pending",
      "contract": 1,
      "order": null,
      "customer_name": "示例客户有限公司",
      "contract_no": "HT2024001",
      "order_no": null,
      "created_at": "2024-01-20T10:00:00Z",
      "updated_at": "2024-01-20T10:00:00Z"
    }
  ]
}
```

### 6.2 创建收款记录
- **URL**: `POST /api/finance/payments/`
- **功能**: 创建新的收款记录
- **权限**: 需要认证

**请求体**:
```json
{
  "customer": 1,
  "payment_date": "2024-01-20",
  "amount": "300000.00",
  "type": "prepayment",
  "type2": "",
  "contract": 1,
  "order": null
}
```

### 6.3 更新收款记录
- **URL**: `PUT /api/finance/payments/{id}/`
- **功能**: 更新收款记录信息
- **权限**: 需要认证

### 6.4 删除收款记录
- **URL**: `DELETE /api/finance/payments/{id}/`
- **功能**: 删除收款记录
- **权限**: 需要认证

### 6.5 获取收款核销状态
- **URL**: `GET /api/finance/payments/{id}/writeoff_status/`
- **功能**: 获取指定收款记录的核销状态信息
- **权限**: 需要认证
- **返回信息**:
  - 收款总金额
  - 已核销金额
  - 剩余可核销金额

**响应示例**:
```json
{
  "payment_amount": "300000.00",
  "total_writeoff": "150000.00",
  "remaining_amount": "150000.00"
}
```

## 7. 核销记录管理接口

### 7.1 获取核销记录列表
- **URL**: `GET /api/finance/verifications/`
- **功能**: 获取核销记录列表，支持多种筛选条件
- **权限**: 需要认证
- **查询参数**:
  - `search`: 搜索核销单号 (string)
  - `type`: 核销类型过滤 (`writeoff`=核销, `reverse`=反核销)
  - `status`: 核销状态 (`draft`=草稿, `confirmed`=已确认, `cancelled`=已取消)
  - `operator`: 操作人ID过滤 (integer)
  - `payment_id`: 到款记录ID过滤 (integer)
  - `writeoff_date_after`: 核销日期起始 (YYYY-MM-DD)
  - `writeoff_date_before`: 核销日期结束 (YYYY-MM-DD)
  - `page`: 页码 (integer, default=1)
  - `page_size`: 每页数量 (integer, default=20)

**响应示例**:
```json
{
  "count": 50,
  "next": "http://localhost:8000/api/finance/verifications/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "writeoff_no": "HX20240125001",
      "writeoff_date": "2024-01-25",
      "operator": "admin",
      "operator_department": "财务部",
      "type": "writeoff",
      "status": "confirmed",
      "amount": "150000.00",
      "contract_no": "HT2024001",
      "customer_name": "示例客户有限公司",
      "payment_id": 1,
      "remark": "预付款核销",
      "has_receivable": false,
      "total_batch_value": "0.00",
      "total_verified_amount": "150000.00",
      "receivable_amount": "0.00",
      "receivable_percentage": "0.00",
      "original_writeoff_no": null,
      "created_at": "2024-01-25T10:00:00Z",
      "updated_at": "2024-01-25T10:00:00Z",
      "items": [
        {
          "id": 1,
          "payment": 1,
          "contract": 1,
          "order": null,
          "delivery": null,
          "amount": "150000.00",
          "writeoff_type": "prepayment",
          "is_batch_related": false,
          "batch_verification_type": null,
          "ratio_percentage": "0.00",
          "description": null,
          "is_receivable": false,
          "batch_value": "0.00",
          "receivable_percentage": "0.00"
        }
      ],
      "payment_details": [
        {
          "id": 1,
          "customer_name": "示例客户有限公司",
          "payment_date": "2024-01-20",
          "amount": "300000.00",
          "type": "prepayment",
          "status": "partial"
        }
      ],
      "delivery_details": [],
      "contract_details": [
        {
          "id": 1,
          "contract_no": "HT2024001",
          "contract_name": "示例客户有限公司",
          "total_amount": "1000000.00",
          "status": "0"
        }
      ],
      "receivable_info": null
    }
  ]
}
```
- **URL**: `GET /api/finance/verifications/`
- **功能**: 获取核销记录列表，支持多种筛选条件
- **权限**: 需要认证
- **查询参数**:
  - `search`: 搜索核销单号 (string)
  - `type`: 核销类型过滤 (`writeoff`=核销, `reverse`=反核销)
  - `status`: 核销状态 (`draft`=草稿, `confirmed`=已确认, `cancelled`=已取消)
  - `operator`: 操作人ID过滤 (integer)
  - `payment_id`: 到款记录ID过滤 (integer)
  - `writeoff_date_after`: 核销日期起始 (YYYY-MM-DD)
  - `writeoff_date_before`: 核销日期结束 (YYYY-MM-DD)
  - `page`: 页码 (integer, default=1)
  - `page_size`: 每页数量 (integer, default=20)

**响应示例**:
```json
{
  "count": 50,
  "next": "http://localhost:8000/api/finance/verifications/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "writeoff_no": "HX20240125001",
      "writeoff_date": "2024-01-25",
      "operator": "admin",
      "operator_department": "财务部",
      "type": "writeoff",
      "status": "confirmed",
      "amount": "150000.00",
      "contract_no": "HT2024001",
      "customer_name": "示例客户有限公司",
      "payment_id": 1,
      "remark": "预付款核销",
      "has_receivable": false,
      "total_batch_value": "0.00",
      "total_verified_amount": "150000.00",
      "receivable_amount": "0.00",
      "receivable_percentage": "0.00",
      "original_writeoff_no": null,
      "created_at": "2024-01-25T10:00:00Z",
      "updated_at": "2024-01-25T10:00:00Z",
      "items": [
        {
          "id": 1,
          "payment": 1,
          "contract": 1,
          "order": null,
          "delivery": null,
          "amount": "150000.00",
          "writeoff_type": "prepayment",
          "is_batch_related": false,
          "batch_verification_type": null,
          "ratio_percentage": "0.00",
          "description": null,
          "is_receivable": false,
          "batch_value": "0.00",
          "receivable_percentage": "0.00"
        }
      ],
      "payment_details": [
        {
          "id": 1,
          "customer_name": "示例客户有限公司",
          "payment_date": "2024-01-20",
          "amount": "300000.00",
          "type": "prepayment",
          "status": "partial"
        }
      ],
      "delivery_details": [],
      "contract_details": [
        {
          "id": 1,
          "contract_no": "HT2024001",
          "contract_name": "示例客户有限公司",
          "total_amount": "1000000.00",
          "status": "0"
        }
      ],
      "receivable_info": null
    }
  ]
}
```

### 1.2 获取核销记录详情
- **URL**: `GET /api/finance/verifications/{id}/`
- **功能**: 获取指定核销记录的详细信息
- **权限**: 需要认证

### 1.3 创建核销记录
- **URL**: `POST /api/finance/verifications/`
- **功能**: 创建新的核销记录，支持批量核销明细
- **权限**: 需要认证
- **特殊功能**:
  - 自动生成核销单号（格式：HX+YYYYMMDD+序号）
  - 验证核销金额不超过到款金额
  - 自动关联发货数据
  - 更新到款状态

**请求体**:
```json
{
  "writeoff_date": "2024-01-25",
  "type": "writeoff",
  "contract_no": "HT2024001",
  "customer_name": "示例客户有限公司",
  "payment_id": 1,
  "operator_id": 1,
  "remark": "预付款核销",
  "items": [
    {
      "payment": 1,
      "amount": "150000.00",
      "writeoff_type": "prepayment",
      "contract_no": "HT2024001",
      "is_batch_related": false,
      "is_receivable": false
    }
  ],
  "pcdata": [
    {
      "htbh": "HT2024001",
      "userid": 1,
      "deliveryDate": "2024-01-20",
      "batchNo": "BATCH001",
      "batchAmount": 100000.00,
      "quantity": 100,
      "headzj": "HEAD001",
      "bobyzj": "BODY001"
    }
  ]
}
```

**响应示例**:
```json
{
  "id": 1,
  "writeoff_no": "HX20240125001",
  "writeoff_date": "2024-01-25",
  "type": "writeoff",
  "status": "confirmed",
  "amount": "150000.00",
  "contract_no": "HT2024001",
  "customer_name": "示例客户有限公司",
  "payment_id": 1,
  "operator_id": 1,
  "remark": "预付款核销",
  "created_at": "2024-01-25T10:00:00Z"
}
```

### 1.4 更新核销记录
- **URL**: `PUT /api/finance/verifications/{id}/`
- **功能**: 更新核销记录信息
- **权限**: 需要认证
- **说明**: 状态变更会自动更新关联记录状态

### 1.5 删除核销记录
- **URL**: `DELETE /api/finance/verifications/{id}/`
- **功能**: 删除核销记录（仅草稿状态可删除）
- **权限**: 需要认证

### 1.6 反核销操作
- **URL**: `POST /api/finance/verifications/{id}/reverse/`
- **功能**: 撤销已确认的核销记录
- **权限**: 需要认证
- **验证规则**:
  - 只能反核销状态为"已确认"的记录
  - 不能重复反核销同一记录
- **操作内容**:
  - 将原核销记录状态改为"已取消"
  - 恢复到款记录状态
  - 恢复发货记录状态
  - 创建反核销记录作为操作日志

**请求体**:
```json
{
  "operator_id": 1
}
```

**响应示例**:
```json
{
  "status": "success",
  "message": "成功反核销 150000.00 元",
  "reversal": {
    "id": 2,
    "writeoff_no": "FHX20240125001",
    "writeoff_date": "2024-01-25",
    "type": "reverse",
    "status": "confirmed",
    "amount": "150000.00",
    "original_writeoff": 1,
    "operator_id": 1
  }
}
```

### 1.7 自动核销功能
- **URL**: `POST /api/finance/verifications/auto_writeoff/`
- **功能**: 根据到款类型自动匹配可核销单据
- **权限**: 需要认证
- **支持类型**:
  - `prepayment`: 预付款自动核销到合同
  - `delivery`: 发货款自动核销到未核销的发货单

**请求体**:
```json
{
  "payment_id": 1,
  "operator_id": 1,
  "writeoff_date": "2024-01-25"
}
```

## 2. 核销明细管理接口

### 2.1 获取核销明细列表
- **URL**: `GET /api/finance/verification-items/`
- **功能**: 获取核销明细记录列表
- **权限**: 需要认证
- **查询参数**:
  - `writeoff`: 核销记录ID过滤 (integer)
  - `payment`: 收款记录ID过滤 (integer)
  - `writeoff_type`: 核销类型过滤 (string)
  - `is_batch_related`: 是否批次相关过滤 (boolean)
  - `is_receivable`: 是否应收账款过滤 (boolean)
  - `page`: 页码 (integer)
  - `page_size`: 每页数量 (integer)

**响应示例**:
```json
{
  "count": 100,
  "results": [
    {
      "id": 1,
      "writeoff": 1,
      "payment": 1,
      "contract": 1,
      "order": null,
      "delivery": null,
      "amount": "150000.00",
      "writeoff_type": "prepayment",
      "is_batch_related": false,
      "batch_verification_type": null,
      "ratio_percentage": "0.00",
      "description": "预付款核销",
      "is_receivable": false,
      "batch_value": "0.00",
      "receivable_percentage": "0.00",
      "payment_no": "PAY20240120001",
      "contract_no": "HT2024001",
      "order_no": null,
      "delivery_no": null,
      "created_at": "2024-01-25T10:00:00Z",
      "updated_at": "2024-01-25T10:00:00Z"
    }
  ]
}
```

### 2.2 获取核销明细详情
- **URL**: `GET /api/finance/verification-items/{id}/`
- **功能**: 获取指定核销明细的详细信息
- **权限**: 需要认证

### 2.3 创建核销明细
- **URL**: `POST /api/finance/verification-items/`
- **功能**: 创建新的核销明细记录
- **权限**: 需要认证

### 2.4 更新核销明细
- **URL**: `PUT /api/finance/verification-items/{id}/`
- **功能**: 更新核销明细信息
- **权限**: 需要认证

### 2.5 删除核销明细
- **URL**: `DELETE /api/finance/verification-items/{id}/`
- **功能**: 删除核销明细记录
- **权限**: 需要认证

## 3. 到款核销状态查询接口

### 3.1 获取到款核销状态
- **URL**: `GET /api/finance/payments/{id}/writeoff_status/`
- **功能**: 查询指定到款记录的核销状态
- **权限**: 需要认证
- **返回信息**:
  - 到款总金额
  - 已核销金额
  - 剩余可核销金额

**响应示例**:
```json
{
  "payment_amount": "300000.00",
  "total_writeoff": "150000.00",
  "remaining_amount": "150000.00"
}
```

## 4. 应收账款管理接口

### 4.1 获取应收账款列表
- **URL**: `GET /api/finance/receivables/`
- **功能**: 获取应收账款列表和统计信息
- **权限**: 需要认证
- **查询参数**:
  - `customer_name`: 客户名称过滤 (string)
  - `contract_no`: 合同编号过滤 (string)
  - `status`: 状态过滤 (`pending`, `partial`, `completed`, `overdue`)
  - `start_date`: 开始日期过滤 (YYYY-MM-DD)
  - `end_date`: 结束日期过滤 (YYYY-MM-DD)
  - `page`: 页码 (integer)
  - `page_size`: 每页数量 (integer)

**响应示例**:
```json
{
  "count": 25,
  "results": [
    {
      "id": 1,
      "customer_name": "示例客户有限公司",
      "contract_no": "HT2024001",
      "total_batch_value": "500000.00",
      "total_verified_amount": "300000.00",
      "receivable_amount": "200000.00",
      "receivable_percentage": "40.00",
      "writeoff_date": "2024-01-25",
      "status": "confirmed",
      "overdue_days": 0,
      "receivable_status": "partial"
    }
  ]
}
```

### 4.2 获取应收账款统计
- **URL**: `GET /api/finance/receivables/stats/`
- **功能**: 获取应收账款总体统计信息
- **权限**: 需要认证

**响应示例**:
```json
{
  "total_amount": "5000000.00",
  "received_amount": "3000000.00",
  "pending_amount": "1500000.00",
  "overdue_amount": "500000.00",
  "total_count": 25,
  "pending_count": 8,
  "partial_count": 15,
  "overdue_count": 2,
  "completed_count": 0
}
```

### 4.3 获取应收账款详情
- **URL**: `GET /api/finance/receivables/{id}/detail/`
- **功能**: 获取指定应收账款的详细信息
- **权限**: 需要认证

### 4.4 核销应收账款
- **URL**: `POST /api/finance/receivables/{id}/verify/`
- **功能**: 对指定应收账款进行核销
- **权限**: 需要认证

**请求体**:
```json
{
  "amount": "100000.00"
}
```

**响应示例**:
```json
{
  "message": "核销成功",
  "receivable_amount": "100000.00"
}
```

## 5. 发货管理接口

### 5.1 创建发货记录
- **URL**: `POST /api/finance/zsgcdeliveries/`
- **功能**: 创建发货记录（核销时自动调用）
- **权限**: 需要认证

**请求体**:
```json
{
  "htbh": "HT2024001",
  "id": 1,
  "delivery": {
    "deliveryDate": "2024-01-20",
    "batchNo": "BATCH001",
    "batchAmount": 100000.00,
    "quantity": 100,
    "headzj": "HEAD001",
    "bobyzj": "BODY001"
  }
}
```

## 6. 数据模型说明

### 6.1 核销记录模型 (WriteOff)
```json
{
  "id": "主键ID",
  "writeoff_no": "核销单号（唯一）",
  "writeoff_date": "核销日期",
  "operator": "核销人用户ID",
  "type": "核销类型（writeoff/reverse）",
  "original_writeoff": "原核销记录ID（反核销时使用）",
  "status": "状态（draft/confirmed/cancelled）",
  "amount": "核销金额",
  "contract_no": "合同编号",
  "customer_name": "客户名称",
  "payment_id": "到款记录ID",
  "remark": "备注",
  "has_receivable": "是否有应收账款",
  "total_batch_value": "批次货值总额",
  "total_verified_amount": "已核销金额总额",
  "receivable_amount": "应收账款金额",
  "receivable_percentage": "应收账款比例",
  "created_at": "创建时间",
  "updated_at": "更新时间"
}
```

### 6.2 核销明细模型 (WriteOffItem)
```json
{
  "id": "主键ID",
  "writeoff": "关联核销记录ID",
  "payment": "关联到款记录ID",
  "contract": "关联合同ID",
  "order": "关联订单ID",
  "delivery": "关联发货ID",
  "amount": "核销金额",
  "writeoff_type": "核销类型",
  "is_batch_related": "是否批次相关核销",
  "batch_verification_type": "批次核销类型",
  "ratio_percentage": "核销比例",
  "description": "核销说明",
  "is_receivable": "是否为应收账款记录",
  "batch_value": "批次货值",
  "receivable_percentage": "应收比例",
  "created_at": "创建时间",
  "updated_at": "更新时间"
}
```

### 6.3 发货记录模型 (SalesDelivery)
```json
{
  "id": "主键ID",
  "htbh": "合同号",
  "delivery_date": "发货日期",
  "batch_no": "发货批次",
  "quantity": "发货数量",
  "amount": "发货金额",
  "status": "发货状态",
  "login_id": "用户ID",
  "headzj": "表头主键",
  "bobyzj": "表体主键",
  "writeoff_id": "核销记录ID",
  "is_state": "是否在核销页面显示",
  "created_at": "创建时间",
  "updated_at": "更新时间"
}
```

## 7. 业务流程说明

### 7.1 核销流程
1. **选择到款记录**: 从待核销的到款记录中选择
2. **验证可核销金额**: 检查剩余可核销金额
3. **选择核销明细**: 指定核销的合同、发货等明细
4. **创建核销记录**: 生成核销单号和核销明细
5. **更新相关状态**: 自动更新到款和发货状态
6. **关联发货数据**: 自动创建或更新发货记录

### 7.2 反核销流程
1. **选择核销记录**: 选择需要撤销的核销记录
2. **验证反核销条件**: 检查记录状态和权限
3. **执行反核销**: 撤销原核销记录
4. **恢复相关状态**: 恢复到款和发货的原始状态
5. **创建反核销日志**: 记录反核销操作

## 8. 状态说明

### 8.1 核销状态
- **draft**: 草稿状态，可以修改
- **confirmed**: 已确认，已生效，可以反核销
- **cancelled**: 已取消，通过反核销操作产生

### 8.2 核销类型
- **prepayment**: 预付款核销
- **material**: 备料款核销
- **arrival**: 到货款核销
- **acceptance**: 验收款核销
- **warranty**: 质保款核销
- **receivable**: 应收账款核销

### 8.3 应收账款状态
- **pending**: 待收款
- **partial**: 部分收款
- **completed**: 已完成
- **overdue**: 逾期（超过30天）

## 9. 错误码说明

| 错误码 | 说明 |
|--------|------|
| 200 | 请求成功 |
| 201 | 创建成功 |
| 400 | 请求参数错误 |
| 401 | 未认证或认证失败 |
| 403 | 权限不足 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

## 10. 注意事项

1. **认证要求**: 所有接口都需要进行JWT认证
2. **日期格式**: 统一使用 `YYYY-MM-DD`
3. **时间格式**: 统一使用 `YYYY-MM-DDTHH:MM:SSZ`
4. **金额格式**: 使用字符串格式，保留两位小数
5. **分页查询**: 默认每页20条记录
6. **搜索功能**: 支持模糊匹配
7. **核销操作**: 会影响收款状态，请谨慎操作
8. **反核销操作**: 需要关联原始核销记录
9. **应收账款计算**: 基于发货批次和核销记录
10. **数据一致性**: 核销操作具有事务性，确保数据一致性

## 11. 技术架构信息

### 11.1 项目技术栈
- **后端框架**: Django 4.2.7
- **API框架**: Django REST Framework 3.14.0
- **认证系统**: djangorestframework-simplejwt 5.3.0
- **API文档**: drf-spectacular 0.26.5
- **跨域支持**: django-cors-headers 4.3.1
- **过滤支持**: django-filter 23.3
- **数据库**: PostgreSQL
- **缓存**: Redis 5.0.1
- **异步任务**: Celery 5.3.4

### 11.2 API设计规范
- 使用RESTful API设计原则
- 统一的JSON响应格式
- 标准HTTP状态码
- JWT Token认证机制
- 支持分页、搜索、过滤
- 自动生成API文档

### 11.3 数据库设计
- 使用Django ORM进行数据建模
- 支持数据库迁移管理
- 外键关系确保数据完整性
- 索引优化查询性能

## 12. 开发环境

### 12.1 环境要求
- Python 3.11+
- Django 4.2.7
- PostgreSQL数据库
- Redis服务

### 12.2 启动命令
```bash
# 启动开发服务器
python manage.py runserver

# 数据库迁移
python manage.py makemigrations
python manage.py migrate

# 创建超级用户
python manage.py createsuperuser
```

### 12.3 API文档访问
- Swagger UI: `http://localhost:8000/api/docs/`
- ReDoc: `http://localhost:8000/api/redoc/`
- API Schema: `http://localhost:8000/api/schema/`

## 13. 使用示例

### 13.1 完整核销流程示例

```bash
# 1. 获取待核销的到款记录列表
GET /api/finance/payments/?status=pending

# 2. 查询到款记录的核销状态
GET /api/finance/payments/1/writeoff_status/

# 3. 创建核销记录
POST /api/finance/verifications/
{
  "writeoff_date": "2024-01-25",
  "type": "writeoff",
  "contract_no": "HT2024001",
  "customer_name": "示例客户有限公司",
  "payment_id": 1,
  "operator_id": 1,
  "remark": "预付款核销",
  "items": [...]
}

# 4. 查询核销记录详情
GET /api/finance/verifications/1/

# 5. 如需反核销
POST /api/finance/verifications/1/reverse/
{
  "operator_id": 1
}
```

### 13.2 应收账款查询示例

```bash
# 1. 获取应收账款统计
GET /api/finance/receivables/stats/

# 2. 获取应收账款列表
GET /api/finance/receivables/?status=pending

# 3. 核销应收账款
POST /api/finance/receivables/1/verify/
{
  "amount": "100000.00"
}
```

---

**文档版本**: v2.0  
**更新日期**: 2024-08-26  
**维护团队**: 财务系统开发团队

> 本文档基于Django REST Framework构建的财务核销系统API接口，涵盖了所有核心业务功能模块。如有疑问或建议，请联系开发团队。

## 11. 使用示例

### 11.1 完整核销流程示例

```bash
# 1. 获取待核销的到款记录列表
GET /api/finance/payments/?status=pending

# 2. 查询到款记录的核销状态
GET /api/finance/payments/1/writeoff_status/

# 3. 创建核销记录
POST /api/finance/verifications/
{
  "writeoff_date": "2024-01-25",
  "type": "writeoff",
  "contract_no": "HT2024001",
  "customer_name": "示例客户有限公司",
  "payment_id": 1,
  "operator_id": 1,
  "remark": "预付款核销",
  "items": [...]
}

# 4. 查询核销记录详情
GET /api/finance/verifications/1/

# 5. 如需反核销
POST /api/finance/verifications/1/reverse/
{
  "operator_id": 1
}
```

### 11.2 应收账款查询示例

```bash
# 1. 获取应收账款统计
GET /api/finance/receivables/stats/

# 2. 获取应收账款列表
GET /api/finance/receivables/?status=pending

# 3. 核销应收账款
POST /api/finance/receivables/1/verify/
{
  "amount": "100000.00"
}
```