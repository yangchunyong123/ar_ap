# 仪表板统计 API 接口文档

## 概述

仪表板统计接口提供系统各模块的统计信息，包括用户数、角色数、权限数、财务数据等，用于前端仪表板展示。

## 接口详情

### 获取仪表板统计数据

**接口地址：** `GET /api/finance/dashboard/stats/`

**请求方式：** GET

**认证要求：** 需要用户登录认证

**请求参数：** 无

**响应格式：**

```json
{
    "success": true,
    "data": {
        "total_users": 1234,           // 总用户数
        "online_users": 89,            // 在线用户数（24小时内活跃）
        "total_roles": 8,              // 系统角色数
        "total_permissions": 45,       // 权限数量
        "total_customers": 156,        // 客户总数
        "total_contracts": 234,        // 合同总数
        "total_payments": 567,         // 到款记录总数
        "total_writeoffs": 123,        // 核销记录总数
        "monthly_stats": {             // 本月统计
            "new_users": 12,           // 本月新增用户
            "new_customers": 8,        // 本月新增客户
            "new_contracts": 15,       // 本月新增合同
            "new_payments": 45,        // 本月新增到款
            "user_growth_rate": 12.5   // 用户增长率（%）
        },
        "server_status": {             // 服务器状态
            "cpu_usage": 45.0,         // CPU使用率（%）
            "memory_usage": 67.0,      // 内存使用率（%）
            "disk_usage": 23.0         // 磁盘使用率（%）
        },
        "visit_stats": {               // 访问统计
            "today_visits": 2345,      // 今日访问量
            "week_visits": 15678,      // 本周访问量
            "month_visits": 67890      // 本月访问量
        },
        "recent_activities": [         // 最近活动
            {
                "username": "张三",
                "activity_type": "登录",
                "time_ago": "5分钟前"
            },
            {
                "username": "李四",
                "activity_type": "编辑",
                "time_ago": "15分钟前"
            },
            {
                "username": "王五",
                "activity_type": "新增",
                "time_ago": "20分钟前"
            },
            {
                "username": "赵六",
                "activity_type": "删除",
                "time_ago": "1小时前"
            }
        ],
        "last_updated": "2024-01-15T10:30:00Z"  // 最后更新时间
    },
    "message": "获取仪表板统计数据成功"
}
```

**错误响应：**

```json
{
    "success": false,
    "error": "获取仪表板统计数据失败: 错误详情"
}
```

## 数据说明

### 基础统计

- **total_users**: 系统总用户数
- **online_users**: 当前在线用户数（基于活跃会话）
- **total_roles**: 系统角色总数
- **total_permissions**: 系统权限总数

### 财务统计

- **total_customers**: 客户总数
- **total_contracts**: 合同总数
- **total_payments**: 到款记录总数
- **total_writeoffs**: 核销记录总数

### 月度统计

- **new_users**: 本月新增用户数
- **new_customers**: 本月新增客户数
- **new_contracts**: 本月新增合同数
- **new_payments**: 本月新增到款数
- **user_growth_rate**: 用户增长率，相对于上个月的百分比变化

### 服务器状态

- **cpu_usage**: 服务器CPU使用率百分比
- **memory_usage**: 服务器内存使用率百分比
- **disk_usage**: 服务器磁盘使用率百分比

### 访问统计

- **today_visits**: 今日网站访问量
- **week_visits**: 本周网站访问量
- **month_visits**: 本月网站访问量

### 最近活动

- **username**: 操作用户名
- **activity_type**: 活动类型（登录、编辑、新增、删除等）
- **time_ago**: 活动发生的相对时间

## 使用示例

### JavaScript/Axios 示例

```javascript
// 获取仪表板统计数据
const getDashboardStats = async () => {
    try {
        const response = await axios.get('/api/finance/dashboard/stats/', {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.data.success) {
            const stats = response.data.data;
            console.log('用户总数:', stats.total_users);
            console.log('在线用户:', stats.online_users);
            console.log('本月新增用户:', stats.monthly_stats.new_users);
            console.log('用户增长率:', stats.monthly_stats.user_growth_rate + '%');
        }
    } catch (error) {
        console.error('获取统计数据失败:', error);
    }
};
```



## 注意事项

1. **认证要求**: 该接口需要用户登录认证，请确保在请求头中包含有效的认证信息
2. **数据更新**: 统计数据为实时计算，每次请求都会返回最新数据
3. **性能考虑**: 建议前端适当缓存数据，避免频繁请求
4. **在线用户**: 在线用户数基于最近24小时内的登录活动计算
5. **增长率计算**: 用户增长率基于本月与上月的新增用户数对比计算

## 错误码说明

- **200**: 请求成功
- **401**: 未认证，需要登录
- **403**: 权限不足
- **500**: 服务器内部错误