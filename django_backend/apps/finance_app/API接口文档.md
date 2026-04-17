# Finance App API 接口文档

## 概述

本文档描述了财务应用（finance_app）的所有API接口，包括客户管理、合同管理、订单管理、收款管理、核销管理等功能模块。

## 基础信息

- **基础URL**: `/api/finance/`
- **认证方式**: Token认证
- **数据格式**: JSON
- **字符编码**: UTF-8

## 接口列表

### 1. 用户管理接口

#### 1.1 获取用户列表
- **URL**: `GET /api/finance/users/`
- **描述**: 获取系统用户列表
- **权限**: 需要认证
- **查询参数**:
  - `search`: 搜索关键词（用户名、邮箱）
  - `page`: 页码
  - `page_size`: 每页数量

**响应示例**:
```json
{
  "count": 10,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "username": "admin",
      "email": "admin@example.com",
      "first_name": "管理员",
      "last_name": "",
      "is_active": true
    }
  ]
}
```

#### 1.2 获取用户详情
- **URL**: `GET /api/finance/users/{id}/`
- **描述**: 获取指定用户详细信息
- **权限**: 需要认证

### 2. 客户管理接口

#### 2.1 获取客户列表
- **URL**: `GET /api/finance/customers/`
- **描述**: 获取客户列表
- **权限**: 需要认证
- **查询参数**:
  - `search`: 搜索关键词（客户名称、编码）
  - `name`: 客户名称过滤
  - `code`: 客户编码过滤
  - `page`: 页码
  - `page_size`: 每页数量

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

#### 2.2 创建客户
- **URL**: `POST /api/finance/customers/`
- **描述**: 创建新客户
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

#### 2.3 更新客户
- **URL**: `PUT /api/finance/customers/{id}/`
- **描述**: 更新客户信息
- **权限**: 需要认证

#### 2.4 删除客户
- **URL**: `DELETE /api/finance/customers/{id}/`
- **描述**: 删除客户
- **权限**: 需要认证

### 3. 合同管理接口

#### 3.1 获取合同列表
- **URL**: `GET /api/finance/contracts/`
- **描述**: 获取销售合同列表（从外部系统同步）
- **权限**: 需要认证
- **查询参数**:
  - `contract_no`: 合同编号
  - `customer_name`: 客户名称
  - `status`: 合同状态（0=执行中, 1=终止, 2=完成）
  - `start_date`: 开始日期（YYYY-MM-DD）
  - `end_date`: 结束日期（YYYY-MM-DD）

**响应示例**:
```json
[
  {
    "id": 1,
    "contract_no": "HT2024001",
    "contract_name": "示例客户有限公司",
    "sign_date": "2024-01-01",
    "total_amount": "1000000.00",
    "status": "0",
    "payment_terms": {
      "prepayment": 30,
      "material": 20,
      "arrival": 30,
      "acceptance": 15,
      "warranty": 5
    },
    "created_at": "2024-01-01T10:00:00Z",
    "updated_at": "2024-01-01T10:00:00Z"
  }
]
```

#### 3.2 获取合同详情
- **URL**: `GET /api/finance/contracts/{contract_no}/`
- **描述**: 获取指定合同详细信息
- **权限**: 需要认证

### 4. 订单管理接口

#### 4.1 获取订单列表
- **URL**: `GET /api/finance/orders/`
- **描述**: 获取销售订单列表
- **权限**: 需要认证
- **查询参数**:
  - `search`: 搜索关键词（订单编号）
  - `contract`: 合同ID过滤
  - `status`: 订单状态过滤
  - `order_date_after`: 订单日期起始
  - `order_date_before`: 订单日期结束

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

### 5. 发货管理接口

#### 5.1 获取发货列表
- **URL**: `GET /api/finance/deliveries/`
- **描述**: 获取销售发货列表
- **权限**: 需要认证
- **查询参数**:
  - `search`: 搜索关键词（合同号、批次号）
  - `htbh`: 合同号过滤
  - `status`: 发货状态过滤
  - `delivery_date_after`: 发货日期起始
  - `delivery_date_before`: 发货日期结束

#### 5.2 获取发货批次列表（外部数据）
- **URL**: `GET /api/finance/zsgcdeliveries/`
- **描述**: 从外部系统获取发货批次数据
- **权限**: 需要认证
- **查询参数**:
  - `contract_no`: 合同编号
  - `start_date`: 开始日期
  - `end_date`: 结束日期

### 6. 收款管理接口

#### 6.1 获取收款列表
- **URL**: `GET /api/finance/payments/`
- **描述**: 获取收款记录列表
- **权限**: 需要认证
- **查询参数**:
  - `search`: 搜索关键词
  - `customer`: 客户ID过滤
  - `type`: 收款类型过滤（prepayment, material, arrival, acceptance, warranty）
  - `status`: 收款状态过滤（pending, partial, completed, cancelled）
  - `payment_date_after`: 收款日期起始
  - `payment_date_before`: 收款日期结束

**响应示例**:
```json
{
  "count": 100,
  "all_verified_amount": "1500000.00",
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
      "created_at": "2024-01-20T10:00:00Z",
      "updated_at": "2024-01-20T10:00:00Z"
    }
  ]
}
```

**字段说明**:
- `count`: 总记录数
- `all_verified_amount`: 系统中所有已核销金额的总和
- `results`: 收款记录列表

#### 6.2 创建收款记录
- **URL**: `POST /api/finance/payments/`
- **描述**: 创建新的收款记录
- **权限**: 需要认证

**请求体**:
```json
{
  "customer": 1,
  "payment_date": "2024-01-20",
  "amount": "300000.00",
  "type": "prepayment",
  "contract": 1
}
```

#### 6.3 获取收款核销状态
- **URL**: `GET /api/finance/payments/{id}/writeoff_status/`
- **描述**: 获取指定收款记录的核销状态信息，包括收款金额、已核销金额、剩余可核销金额以及系统中所有已核销金额的总和
- **权限**: 需要认证

**响应示例**:
```json
{
  "payment_amount": "300000.00",
  "total_writeoff": "150000.00",
  "remaining_amount": "150000.00",
  "all_verified_amount": "2500000.00"
}
```

**字段说明**:
- `payment_amount`: 当前收款记录的金额
- `total_writeoff`: 当前收款记录已核销的金额
- `remaining_amount`: 当前收款记录剩余可核销的金额
- `all_verified_amount`: 系统中所有已核销金额的总和

### 7. 核销管理接口

#### 7.1 获取核销记录列表
- **URL**: `GET /api/finance/verifications/`
- **描述**: 获取核销记录列表
- **权限**: 需要认证
- **查询参数**:
  - `search`: 搜索关键词（核销单号）
  - `type`: 核销类型过滤（writeoff, reverse）
  - `status`: 核销状态过滤（draft, confirmed, cancelled）
  - `writeoff_date_after`: 核销日期起始
  - `writeoff_date_before`: 核销日期结束
  - `operator`: 核销人过滤

**响应示例**:
```json
{
  "count": 20,
  "results": [
    {
      "id": 1,
      "writeoff_no": "WO2024001",
      "writeoff_date": "2024-01-25",
      "operator": {
        "id": 1,
        "username": "admin",
        "first_name": "管理员"
      },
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
      "created_at": "2024-01-25T10:00:00Z",
      "updated_at": "2024-01-25T10:00:00Z"
    }
  ]
}
```

#### 7.2 获取核销记录详情
- **URL**: `GET /api/finance/verifications/{id}/`
- **描述**: 获取指定核销记录的详细信息，包括关联的明细表数据
- **权限**: 需要认证

**响应示例**:
```json
{
  "id": 1,
  "writeoff_no": "WO2024001",
  "writeoff_date": "2024-01-25",
  "operator": {
    "id": 1,
    "username": "admin",
    "first_name": "管理员"
  },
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
  "created_at": "2024-01-25T10:00:00Z",
  "updated_at": "2024-01-25T10:00:00Z",
  "items": [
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
      "description": null,
      "is_receivable": false,
      "batch_value": "0.00",
      "receivable_percentage": "0.00",
      "created_at": "2024-01-25T10:00:00Z",
      "updated_at": "2024-01-25T10:00:00Z"
    }
  ]
}
```

**字段说明**:
- 基础字段与核销记录列表接口相同
- `items`: 关联的核销明细数据数组，包含该核销记录的所有明细信息

#### 7.3 创建核销记录
- **URL**: `POST /api/finance/verifications/`
- **描述**: 创建新的核销记录
- **权限**: 需要认证

**请求体**:
```json
{
  "writeoff_date": "2024-01-25",
  "type": "writeoff",
  "contract_no": "HT2024001",
  "customer_name": "示例客户有限公司",
  "payment_id": 1,
  "remark": "预付款核销",
  "items": [
    {
      "payment": 1,
      "amount": "150000.00",
      "writeoff_type": "prepayment",
      "contract": 1
    }
  ]
}
```

### 8. 核销明细接口

#### 8.1 获取核销明细列表
- **URL**: `GET /api/finance/verification-items/`
- **描述**: 获取核销明细列表
- **权限**: 需要认证
- **查询参数**:
  - `writeoff`: 核销记录ID过滤
  - `payment`: 收款记录ID过滤
  - `writeoff_type`: 核销类型过滤
  - `is_batch_related`: 是否批次相关过滤
  - `is_receivable`: 是否应收账款过滤

**响应示例**:
```json
{
  "count": 50,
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
      "description": null,
      "is_receivable": false,
      "batch_value": "0.00",
      "receivable_percentage": "0.00",
      "created_at": "2024-01-25T10:00:00Z",
      "updated_at": "2024-01-25T10:00:00Z"
    }
  ]
}
```

### 9. 应收账款接口

#### 9.1 获取应收账款列表
- **URL**: `GET /api/finance/receivables/`
- **描述**: 获取应收账款列表和统计信息
- **权限**: 需要认证
- **查询参数**:
  - `customer_name`: 客户名称过滤
  - `contract_no`: 合同编号过滤
  - `start_date`: 开始日期过滤
  - `end_date`: 结束日期过滤
  - `status`: 状态过滤

**响应示例**:
```json
{
  "summary": {
    "total_amount": "5000000.00",
    "received_amount": "3000000.00",
    "pending_amount": "1500000.00",
    "overdue_amount": "500000.00",
    "total_count": 25,
    "received_count": 15,
    "pending_count": 8,
    "overdue_count": 2
  },
  "results": [
    {
      "contract_no": "HT2024001",
      "customer_name": "示例客户有限公司",
      "total_amount": "1000000.00",
      "received_amount": "600000.00",
      "receivable_amount": "400000.00",
      "overdue_amount": "0.00",
      "status": "pending",
      "last_payment_date": "2024-01-20",
      "deliveries": [
        {
          "batch_no": "BATCH001",
          "delivery_date": "2024-01-15",
          "amount": "500000.00",
          "verified_amount": "300000.00",
          "receivable_amount": "200000.00"
        }
      ]
    }
  ]
}
```

#### 9.2 获取应收账款详情
- **URL**: `GET /api/finance/receivables/{contract_no}/detail/`
- **描述**: 获取指定合同的应收账款详细信息
- **权限**: 需要认证

#### 9.3 核销应收账款
- **URL**: `POST /api/finance/receivables/{contract_no}/writeoff/`
- **描述**: 对指定合同进行应收账款核销
- **权限**: 需要认证

**请求体**:
```json
{
  "payment_id": 1,
  "writeoff_amount": "200000.00",
  "remark": "应收账款核销"
}
```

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

## 数据模型说明

### 客户模型 (Customer)
- `id`: 主键
- `name`: 客户名称
- `code`: 客户编码（唯一）
- `contact`: 联系人
- `phone`: 联系电话
- `address`: 地址
- `created_at`: 创建时间
- `updated_at`: 更新时间

### 销售合同模型 (SalesContract)
- `id`: 主键
- `contract_no`: 合同编号（唯一）
- `contract_name`: 客户名称
- `sign_date`: 签订日期
- `total_amount`: 总金额
- `status`: 状态（0=执行中, 1=终止, 2=完成）
- `payment_terms`: 付款条款（JSON格式）
- `created_at`: 创建时间
- `updated_at`: 更新时间

### 销售订单模型 (SalesOrder)
- `id`: 主键
- `order_no`: 订单编号（唯一）
- `contract`: 关联合同
- `order_date`: 订单日期
- `order_amount`: 订单金额
- `status`: 状态（pending, processing, completed, cancelled）
- `created_at`: 创建时间
- `updated_at`: 更新时间

### 销售发货模型 (SalesDelivery)
- `id`: 主键
- `htbh`: 合同号
- `delivery_date`: 发货日期
- `batch_no`: 发货批次
- `quantity`: 发货数量
- `amount`: 发货金额
- `status`: 状态（pending, shipped, received, returned）
- `login_id`: 用户ID
- `headzj`: 表头主键
- `bobyzj`: 表体主键
- `writeoff_id`: 核销记录表ID
- `is_state`: 是否在核销页面显示
- `created_at`: 创建时间
- `updated_at`: 更新时间

### 收款模型 (Payment)
- `id`: 主键
- `customer`: 关联客户
- `payment_date`: 收款日期
- `amount`: 收款金额
- `type`: 收款类型（prepayment, material, arrival, acceptance, warranty）
- `type2`: 收款类型2
- `status`: 状态（pending, partial, completed, cancelled）
- `contract`: 关联合同
- `order`: 关联订单
- `created_at`: 创建时间
- `updated_at`: 更新时间

### 核销记录模型 (WriteOff)
- `id`: 主键
- `writeoff_no`: 核销单号（唯一）
- `writeoff_date`: 核销日期
- `operator`: 核销人
- `type`: 核销类型（writeoff, reverse）
- `original_writeoff`: 原核销记录（反核销时使用）
- `status`: 状态（draft, confirmed, cancelled）
- `amount`: 核销金额
- `contract_no`: 合同编号
- `customer_name`: 客户名称
- `payment_id`: 到款ID
- `remark`: 备注
- `has_receivable`: 是否有应收账款
- `total_batch_value`: 批次货值总额
- `total_verified_amount`: 已核销金额总额
- `receivable_amount`: 应收账款金额
- `receivable_percentage`: 应收账款比例
- `created_at`: 创建时间
- `updated_at`: 更新时间

### 核销明细模型 (WriteOffItem)
- `id`: 主键
- `writeoff`: 关联核销记录
- `payment`: 关联到款
- `contract`: 关联合同
- `order`: 关联订单
- `delivery`: 关联发货
- `amount`: 核销金额
- `writeoff_type`: 核销类型（prepayment, material, arrival, acceptance, warranty, receivable）
- `is_batch_related`: 是否批次相关核销
- `batch_verification_type`: 批次核销类型
- `ratio_percentage`: 核销比例
- `description`: 核销说明
- `is_receivable`: 是否为应收账款记录
- `batch_value`: 批次货值
- `receivable_percentage`: 应收比例
- `created_at`: 创建时间
- `updated_at`: 更新时间

## 注意事项

1. 所有接口都需要进行身份认证
2. 日期格式统一使用 `YYYY-MM-DD`
3. 时间格式统一使用 `YYYY-MM-DDTHH:MM:SSZ`
4. 金额字段使用字符串格式，保留两位小数
5. 分页查询默认每页20条记录
6. 搜索功能支持模糊匹配
7. 部分接口会从外部系统同步数据，响应时间可能较长
8. 核销操作会影响收款状态，请谨慎操作
9. 反核销操作需要关联原始核销记录
10. 应收账款计算基于发货批次和核销记录




现在到款金额页面核销的时候，到款金额小于货值总额，货值总额减去到款金额，得到的结果就是应收账款金额，下次到款核销的时候需要用当前到款部分金额取核销上次剩余货款金额，直到核销完成。


到款金额页面在进行核销的时候现在汇总批次金额在第一次核销的大于到款货值，下一次核销会显示出来，目前如果有新得发货会合并到上一次货值中，会存在和下金额混淆（方案一分组汇总：在前端把“历史未核销批次”和“本次新批次”拆成两个汇总区。增加标识字段：后端返回字段标记批次来源（历史未核销/新发货），前端按来源分组展示）