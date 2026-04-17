# Vue Admin Backend

基于Django + DRF的Vue核销系统后端API

## 功能特性

- 🔐 JWT认证系统
- 👥 用户管理（CRUD + 状态切换）
- 🛡️ 角色管理（CRUD + 权限分配）
- 🔑 权限管理（树形结构 + 类型分类）
- 📊 统一API响应格式
- 🔍 高级过滤和搜索
- 📄 分页支持
- 📚 自动API文档生成

## 技术栈

- **框架**: Django 4.2.7
- **API**: Django REST Framework 3.14.0
- **认证**: JWT (djangorestframework-simplejwt)
- **数据库**: PostgreSQL
- **文档**: drf-spectacular (Swagger)
- **跨域**: django-cors-headers

## 快速开始

### 1. 环境准备

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 数据库配置

```bash
# 复制环境变量文件
cp .env.example .env

# 编辑.env文件，配置数据库连接信息
# 确保PostgreSQL服务已启动并创建了对应的数据库
```

### 3. 数据库迁移

```bash
# 生成迁移文件
python manage.py makemigrations

# 执行迁移
python manage.py migrate

# 初始化数据
python manage.py shell < scripts/init_data.py
```

### 4. 启动服务

```bash
# 启动开发服务器
python manage.py runserver

# 服务将在 http://127.0.0.1:8000 启动
```

## API文档

启动服务后，可以访问以下地址查看API文档：

- **Swagger UI**: http://127.0.0.1:8000/api/docs/
- **ReDoc**: http://127.0.0.1:8000/api/redoc/
- **OpenAPI Schema**: http://127.0.0.1:8000/api/schema/

## 默认账户

初始化数据后，系统会创建以下默认账户：

| 角色 | 邮箱 | 密码 | 权限 |
|------|------|------|------|
| 超级管理员 | admin@example.com | 123456 | 所有权限 |
| 管理员 | manager@example.com | 123456 | 除删除外的所有权限 |
| 普通用户 | user@example.com | 123456 | 仅查看权限 |

## API接口

### 认证接口

- `POST /api/auth/login/` - 用户登录
- `POST /api/auth/logout/` - 用户登出
- `POST /api/auth/register/` - 用户注册
- `GET /api/auth/user-info/` - 获取当前用户信息
- `POST /api/auth/change-password/` - 修改密码
- `POST /api/auth/refresh-token/` - 刷新令牌

### 用户管理接口

- `GET /api/users/` - 用户列表
- `POST /api/users/` - 创建用户
- `GET /api/users/{id}/` - 用户详情
- `PUT /api/users/{id}/` - 更新用户
- `DELETE /api/users/{id}/` - 删除用户
- `PATCH /api/users/{id}/toggle_status/` - 切换用户状态
- `GET /api/users/profile/` - 获取个人信息
- `PATCH /api/users/update_profile/` - 更新个人信息

### 角色管理接口

- `GET /api/roles/` - 角色列表
- `POST /api/roles/` - 创建角色
- `GET /api/roles/{id}/` - 角色详情
- `PUT /api/roles/{id}/` - 更新角色
- `DELETE /api/roles/{id}/` - 删除角色
- `PATCH /api/roles/{id}/toggle_status/` - 切换角色状态
- `POST /api/roles/{id}/assign_users/` - 为角色分配用户
- `DELETE /api/roles/{id}/remove_users/` - 移除角色下的用户

### 权限管理接口

- `GET /api/permissions/` - 权限列表
- `POST /api/permissions/` - 创建权限
- `GET /api/permissions/{id}/` - 权限详情
- `PUT /api/permissions/{id}/` - 更新权限
- `DELETE /api/permissions/{id}/` - 删除权限
- `PATCH /api/permissions/{id}/toggle_status/` - 切换权限状态
- `GET /api/permissions/tree/` - 获取权限树形结构
- `GET /api/permissions/menu_tree/` - 获取菜单权限树
- `GET /api/permissions/{id}/children/` - 获取子权限列表

## 项目结构

```
django_backend/
├── apps/                   # 应用目录
│   ├── authentication/    # 认证模块
│   ├── users/             # 用户管理
│   ├── roles/             # 角色管理
│   ├── permissions/       # 权限管理
│   └── common/            # 通用模块
├── config/                # 项目配置
├── scripts/               # 脚本文件
├── logs/                  # 日志文件
├── media/                 # 媒体文件
├── staticfiles/           # 静态文件
├── requirements.txt       # 依赖包
├── manage.py             # Django管理脚本
└── README.md             # 项目说明
```

## 开发说明

### 数据模型关系

- **User**: 用户模型，继承Django的AbstractUser
- **Role**: 角色模型，与User多对多关系
- **Permission**: 权限模型，支持树形结构，与Role多对多关系
- **UserRole**: 用户角色关联表
- **RolePermission**: 角色权限关联表

### 权限类型

- **menu**: 菜单权限，用于控制页面访问
- **button**: 按钮权限，用于控制操作按钮显示
- **api**: API权限，用于控制接口访问

### 响应格式

所有API接口都使用统一的响应格式：

```json
{
  "code": 200,
  "message": "操作成功",
  "data": {}
}
```

### 分页格式

列表接口支持分页，响应格式：

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "results": [],
    "pagination": {
      "count": 100,
      "current_page": 1,
      "total_pages": 5,
      "page_size": 20,
      "has_next": true,
      "has_previous": false
    }
  }
}
```

## 部署说明

### 生产环境配置

1. 设置 `DEBUG=False`
2. 配置正确的 `ALLOWED_HOSTS`
3. 使用强密码的 `SECRET_KEY`
4. 配置生产数据库
5. 配置静态文件服务
6. 配置日志记录

### Docker部署

```dockerfile
# Dockerfile示例
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

## 许可证

MIT License


 total_batch_value : 批次货值总额
- total_verified_amount : 已核销金额总额
- receivable_amount : 应收账款金额
- receivable_percentage : 应收账款比例
### 3. 问题分析
您提到的数据：

- 合同金额：¥17,160.00
- 核销金额：¥10,868.00
- 应收账款：¥3,260.40
### 4. 关键发现
应收账款直接使用核销记录中的应收金额字段，不再进行固定比例计算。

在您的案例中：

- 系统直接使用核销记录中的应收金额数据
- 合同金额¥17,160.00在应收账款计算中并未直接使用
### 5. 业务逻辑说明
根据代码逻辑，这个设计基于以下业务场景：

1. 应收账款直接来源于核销记录的应收金额字段
2. 不再使用固定比例计算
3. 这种方式确保应收账款数据的准确性和灵活性
### 6. 建议
当前系统已优化为直接使用核销记录中的应收金额字段，不再使用固定比例计算，这样可以确保数据的准确性和灵活性。如果需要基于合同金额计算应收账款，可以在核销记录创建时直接设置相应的应收金额值。