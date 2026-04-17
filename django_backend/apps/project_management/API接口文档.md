# Project Management API 接口文档

## 概述

Project Management 应用提供了项目管理相关的 API 接口，包括项目信息、应付合同、应收合同、子项目、客户信息等功能模块。

## 基础信息

- **基础URL**: `/api/project_management/`
- **认证方式**: Token 认证
- **数据格式**: JSON
- **字符编码**: UTF-8

## 通用响应格式

### 成功响应
```json
{
    "code": 200,
    "message": "success",
    "data": {
        // 具体数据内容
    }
}
```

### 错误响应
```json
{
    "code": 400,
    "message": "错误信息",
    "data": null
}
```

## API 接口列表

### 1. 项目管理

#### 1.1 添加项目
- **URL**: `POST /api/project_management/Addxm/`
- **描述**: 创建新项目
- **请求体**:
```json
{
    "xmname": "项目名称",
    "xmnumber": "XM001",
    "xmstatus": "进行中",
    "ssbm": "所属部门",
    "xmtype": "项目类型",
    "sjxm": "上级项目",
    "sjxmname": "上级项目名称",
    "sjxmnumber": "SJ001",
    "xmgk": "项目概况",
    "cjr": "创建人"
}
```

#### 1.2 项目分页查询
- **URL**: `GET /api/project_management/XmCheck/{page}/`
- **描述**: 分页查询已上传的项目列表
- **路径参数**:
  - `page`: 页码（从1开始，每页显示10条记录）

- **响应示例**:
```json
{
    "code": 200,
    "message": "success",
    "data": [
        {
            "id": 1,
            "mxmmc": "项目名称",
            "mxmbh": "项目编号",
            "xmstatus": "项目状态",
            "ssbm": "所属部门",
            "xmtype": "项目类型",
            "sjxm": "上级项目"
        }
    ]
}
```

#### 1.3 项目搜索
- **URL**: `GET /api/project_management/xmserach/`
- **描述**: 搜索项目列表，用于项目页面的项目信息展示
- **请求参数**:
  - `search` (可选): 搜索关键词（项目名称、项目编号）
  - `xmstatus` (可选): 项目状态筛选
  - `xmtype` (可选): 项目类型筛选
  - `ssbm` (可选): 所属部门筛选
  - `cjr` (可选): 创建人筛选

- **响应示例**:
```json
{
    "code": 200,
    "message": "success",
    "data": [
        {
            "id": 1,
            "xmname": "项目名称",
            "xmnumber": "XM001",
            "xmstatus": "进行中",
            "ssbm": "所属部门",
            "xmtype": "项目类型",
            "sjxm": "上级项目",
            "sjxmname": "上级项目名称",
            "sjxmnumber": "SJ001",
            "xmgk": "项目概况",
            "cjr": "创建人",
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:00:00Z",
            "is_active": true
        }
    ]
}
```

#### 1.4 上级项目查询
- **URL**: `GET /api/project_management/sjxmcheck/{id}/`
- **描述**: 查询指定项目的上级项目信息
- **路径参数**:
  - `id`: 项目ID

#### 1.5 上级项目搜索
- **URL**: `GET /api/project_management/sjxmcheck/{page}/`
- **描述**: 查询前端项目绑定OA项目的上级项目弹窗（分页查询）
- **路径参数**:
  - `page`: 页码（默认为1）
- **查询参数**:
  - `id`: 项目类型ID
- **响应示例**:
```json
{
  "current_page": 1,
  "total_pages": 5,
  "results": [
    {
      "id": 1,
      "xmname": "项目名称",
      "xmbh": "项目编号",
      "xmtype": 1
    }
  ],
  "total": 50
}
```

#### 1.6 子项目管理
- **URL**: `GET /api/project_management/zxm/`
- **描述**: 查询本地数据库获得子项目信息，点击页面的二级展开查询OA数据的项目信息结构
- **查询参数**:
  - `data`: 项目编号（必需）
- **响应示例**:
```json
[
  {
    "id": 1,
    "mxmid": "子项目ID",
    "mxmmc": "子项目名称",
    "mxmbh": "子项目编号",
    "cjr": "创建人",
    "create_time": "2024-01-01",
    "ssbm": "所属部门",
    "hasChildren": "true"
  }
]
```

#### 1.7 OA项目查询
- **URL**: `GET /api/project_management/oaxmcheck/{page}/`
- **描述**: 查询OA正式系统的父项目信息（分页查询）
- **路径参数**:
  - `page`: 页码（默认为1）
- **响应示例**:
```json
{
  "data": [
    {
      "id": 1,
      "mxmmc": "OA父项目名称",
      "mxmbh": "OAFXM001",
      "tbbm": "申报部门",
      "cjr": "李四",
      "modedatacreatedate": "2024-01-10"
    }
  ],
  "total_count": 300,
  "total_pages": 30,
  "current_page": 1,
  "page_size": 10
}
```

#### 1.8 项目绑定
- **URL**: `POST /api/project_management/xm_binding/`
- **描述**: 项目绑定操作

#### 1.9 项目绑定数据
- **URL**: `GET /api/project_management/xmbddata/`
- **描述**: 获取项目绑定相关数据

#### 1.10 销售项目上级搜索
- **URL**: `GET /api/project_management/xsxmsjserach/{page}/`
- **描述**: 前端销售项目绑定时选择本地上级项目的查询功能（分页查询）
- **路径参数**:
  - `page`: 页码（默认为1）
- **查询参数**:
  - `data`: 项目名称搜索关键词
- **响应示例**:
```json
{
  "current_page": 1,
  "total_pages": 3,
  "results": [
    {
      "id": 1,
      "xmname": "销售项目A",
      "xmbh": "XS001",
      "xmtype": 1
    }
  ],
  "total": 25
}
```

#### 1.11 销售项目OA搜索
- **URL**: `GET /api/project_management/xsxmoaserach/{page}/`
- **描述**: 前端销售项目绑定时选择OA项目的查询功能（分页查询）
- **路径参数**:
  - `page`: 页码（默认为1）
- **查询参数**:
  - `data`: 项目名称搜索关键词
- **响应示例**:
```json
{
  "data": [
    {
      "id": 1,
      "mxmmc": "OA项目名称",
      "mxmbh": "OA001",
      "tbbm": "申报部门",
      "cjr": "创建人",
      "modedatacreatedate": "2024-01-01"
    }
  ],
  "total_count": 100,
  "total_pages": 10,
  "current_page": 1,
  "page_size": 10
}
```

#### 1.12 采购项目上级搜索
- **URL**: `GET /api/project_management/cgxmcgserach/{page}/`
- **描述**: 前端采购项目绑定时选择本地上级项目的查询功能（分页查询）
- **路径参数**:
  - `page`: 页码（默认为1）
- **查询参数**:
  - `data`: 项目名称搜索关键词
- **响应示例**:
```json
{
  "current_page": 1,
  "total_pages": 2,
  "results": [
    {
      "id": 1,
      "xmname": "采购项目B",
      "xmbh": "CG001",
      "xmtype": 2
    }
  ],
  "total": 15
}
```

#### 1.13 采购项目OA搜索
- **URL**: `GET /api/project_management/cgxmoaserach/{page}/`
- **描述**: 前端采购项目绑定时选择OA项目的查询功能（分页查询）
- **路径参数**:
  - `page`: 页码（默认为1）
- **查询参数**:
  - `data`: 项目名称搜索关键词
- **响应示例**:
```json
{
  "data": [
    {
      "id": 2,
      "mxmmc": "OA采购项目",
      "mxmbh": "OACG001",
      "tbbm": "采购部门",
      "cjr": "张三",
      "modedatacreatedate": "2024-01-15"
    }
  ],
  "total_count": 50,
  "total_pages": 5,
  "current_page": 1,
  "page_size": 10
}
```

#### 1.14 OA功能显示客户
- **URL**: `GET /api/project_management/oa_gnxs_kh/{page}/`
- **描述**: 查询OA国内销售的客户信息（分页查询）
- **路径参数**:
  - `page`: 页码（默认为1）
- **响应示例**:
```json
{
  "data": [
    {
      "khbm": "KH001",
      "khqc": "客户全称A"
    }
  ],
  "total_count": 200,
  "total_pages": 20,
  "current_page": 1,
  "page_size": 10
}
```

### 2. 合同管理

#### 2.1 应收合同搜索
- **URL**: `GET /api/project_management/serachysht/`
- **描述**: 搜索应收合同列表
- **请求参数**:
  - `search` (可选): 搜索关键词（合同名称、合同编号）
  - `khname` (可选): 客户名称筛选
  - `xm_id` (可选): 项目ID筛选

- **响应示例**:
```json
{
    "code": 200,
    "message": "success",
    "data": [
        {
            "id": 1,
            "htname": "应收合同名称",
            "htbumber": "YS001",
            "khname": "客户名称",
            "khnumber": "KH001",
            "gjr": "跟进人",
            "bm": "部门",
            "htje": "200000.00",
            "hkje": "100000.00",
            "status": "1",
            "xm_id": 1,
            "zxm_id": 1,
            "ncc_vbillcode": "NCC单据号",
            "nccdjh": "NCC单据号2"
        }
    ]
}
```

#### 2.2 应付合同搜索
- **URL**: `GET /api/project_management/serachyfht/`
- **描述**: 搜索应付合同列表
- **请求参数**:
  - `search` (可选): 搜索关键词（合同名称、合同编号）
  - `gys` (可选): 供应商筛选
  - `xm_id` (可选): 项目ID筛选

- **响应示例**:
```json
{
    "code": 200,
    "message": "success",
    "data": [
        {
            "id": 1,
            "htname": "合同名称",
            "htnumber": "HT001",
            "htdate": "2024-01-01",
            "gys": "供应商名称",
            "gysnumber": "GYS001",
            "jbr": "经办人",
            "bm": "部门",
            "htje": "100000.00",
            "fkje": "50000.00",
            "status": "1",
            "xm_id": 1,
            "zxm_id": 1,
            "ncchtbtzj": "NCC合同标识"
        }
    ]
}
```

#### 2.3 OA应收合同查询
- **URL**: `GET /api/project_management/oaxshtcheck/`
- **描述**: 查询OA系统中的应收合同信息

#### 2.4 OA采购合同查询
- **URL**: `GET /api/project_management/oacghtcheck/`
- **描述**: 查询OA系统中的采购合同信息

### 3. 客户管理

#### 3.1 OA客户数据
- **URL**: `GET /api/project_management/oakhdata/`
- **描述**: 获取OA系统中的客户数据
- **请求参数**:
  - `search` (可选): 搜索关键词
  - `jtkhcode` (可选): 集团客户编码筛选

#### 3.2 客户查询合同
- **URL**: `GET /api/project_management/khcxht/`
- **描述**: 根据客户查询相关合同信息
- **请求参数**:
  - `khname` (可选): 客户名称
  - `khcode` (可选): 客户编码

#### 3.3 集团客户添加检查
- **URL**: `GET /api/project_management/check_JtkhAdd/`
- **描述**: 检查集团客户添加相关信息（ViewSet接口）
- **支持方法**: GET, POST, PUT, DELETE

#### 3.4 集团客户与OA客户绑定
- **URL**: `POST /api/project_management/jtkh_oakh_bind/`
- **描述**: 集团客户与OA客户的绑定操作

### 4. 数据同步与检查

#### 4.1 NCC数据同步
- **URL**: `GET /api/project_management/nccdata/`
- **描述**: 同步NCC系统数据
- **请求参数**:
  - `sync_type` (可选): 同步类型
  - `date_range` (可选): 日期范围

#### 4.2 NCC项目数据
- **URL**: `GET /api/project_management/nccxmdata/`
- **描述**: 获取NCC系统中的项目数据
- **请求参数**:
  - `project_code` (可选): 项目编码
  - `project_name` (可选): 项目名称

#### 4.3 NCC合同数据
- **URL**: `GET /api/project_management/nccshtdata/`
- **描述**: 获取NCC系统中的合同数据
- **请求参数**:
  - `contract_code` (可选): 合同编码
  - `contract_type` (可选): 合同类型

### 5. 其他功能接口

#### 5.1 数据导入
- **URL**: `POST /api/project_management/import_data/`
- **描述**: 批量导入数据接口
- **请求体**:
```json
{
    "data_type": "project|contract|customer",
    "file_data": "base64编码的文件数据",
    "options": {
        "overwrite": true,
        "validate_only": false
    }
}
```

#### 5.2 数据导出
- **URL**: `GET /api/project_management/export_data/`
- **描述**: 数据导出接口
- **请求参数**:
  - `data_type`: 导出数据类型（project|contract|customer）
  - `format`: 导出格式（excel|csv|json）
  - `date_from` (可选): 开始日期
  - `date_to` (可选): 结束日期

## 错误码说明

| 错误码 | 说明 |
|--------|------|
| 200 | 请求成功 |
| 400 | 请求参数错误 |
| 401 | 未授权访问 |
| 403 | 权限不足 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

## 注意事项

1. 所有请求都需要在 Header 中携带认证 Token
2. 所有时间字段均为 ISO 8601 格式
3. 分页参数 `page` 从 1 开始
4. 删除操作为软删除，会将 `is_active` 字段设置为 `false`
5. 所有金额字段均为字符串格式，保持精度
6. 状态字段 `status` 为字符串类型，"1" 表示正常状态

## 联系方式

如有问题，请联系后端开发团队。

---

**文档版本**: v1.0  
**更新时间**: 2024-01-01  
**维护人员**: 后端开发团队