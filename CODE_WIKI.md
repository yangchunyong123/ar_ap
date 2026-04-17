# Code Wiki｜Vue 核销系统（前后端一体仓库）

## 1. 这个项目做什么（业务与功能）

本仓库是一套“资金核销 + 项目管理”的内部系统，核心目标是围绕**销售合同**与**到款/发货批次**，完成资金的**核销记录管理**、**应收账款管理**、**合同终止结算**、**合同变更后的预付款/超额预付款处理（含双阶段核销）**，并提供与外部 **OA 系统**（SQL Server）及 **NCC/Oracle** 的部分数据对接能力。

已实现的业务功能可从“前端菜单 + 后端路由”直接验证：

- 统一登录与权限体系（JWT + RBAC：用户/角色/权限树）
- 资金核销域（核心）
  - 合同列表/合同详情（从 OA 拉取并与本地状态联动过滤）
  - 到款管理、核销记录、核销明细、应收账款统计与管理
  - 合同终止结算
  - 合同变更管理（金额增加触发补交；金额减少触发双阶段核销）
  - 核销执行管理（预付款核销）
  - 补交管理
- 项目管理域
  - 本地项目新增/分页查询
  - 本地项目与 OA 项目建立绑定关系
  - OA 销售/采购合同检索、客户数据查询（用于绑定/汇总类业务）

## 2. 技术栈与总体架构

### 2.1 技术栈

- 前端：Vue 3 + Vite + Vue Router + Pinia + Ant Design Vue + Axios + TailwindCSS（见 [package.json](file:///workspace/package.json#L1-L34)）
- 后端：Django + Django REST Framework + SimpleJWT + drf-spectacular（Swagger / ReDoc）（见 [requirements.txt](file:///workspace/django_backend/requirements.txt#L1-L13)、[urls.py](file:///workspace/django_backend/config/urls.py#L10-L25)）
- 数据库/集成：后端存在**多数据库连接**，包括：
  - 默认库（SQL Server / mssql）
  - Oracle（NCC）
  - OA SQL Server（用于大量原生 SQL 查询 OA 表）
  - 配置见 [settings.py](file:///workspace/django_backend/config/settings.py#L74-L111)（注意：文件内包含硬编码敏感信息，Wiki 不展开具体值）

### 2.2 架构分层（逻辑视图）

```mermaid
flowchart LR
  U[用户浏览器] -->|Vue3 SPA| FE[前端 Web 应用\nsrc/*]
  FE -->|Axios + JWT| API[Django REST API\n/api/*]
  API -->|ORM| DB1[(本地业务库\nSalesContract/WriteOff...)]
  API -->|connections[...] 原生 SQL| OA[(OA SQL Server\n合同/客户/项目等表)]
  API -->|Oracle driver| NCC[(Oracle NCC\n部分数据源)]
```

前后端之间的契约以 REST API 为主：

- API baseURL：由 `VITE_API_BASE_URL` 控制（见 [api/index.js](file:///workspace/src/api/index.js#L8-L21)、[.env.development](file:///workspace/.env.development#L1-L2)）
- JWT 过期刷新：前端拦截 401 自动调用 `/api/auth/refresh-token/`（见 [api/index.js](file:///workspace/src/api/index.js#L126-L160)、[authentication/views.py](file:///workspace/django_backend/apps/authentication/views.py#L126-L141)）

## 3. 仓库结构导览（你该从哪里读起）

### 3.1 顶层目录

- 前端源码：[/workspace/src](file:///workspace/src)
- 前端构建产物：[/workspace/dist](file:///workspace/dist)（已生成静态资源，适合快速预览，但开发以 src 为准）
- 后端工程：[/workspace/django_backend](file:///workspace/django_backend)
- 前端环境变量：[/workspace/.env.development](file:///workspace/.env.development)、[/workspace/.env.production](file:///workspace/.env.production)
- 文档与需求材料：[/workspace/API_DOCUMENTATION.md](file:///workspace/API_DOCUMENTATION.md)、[/workspace/核销执行管理_补充协议金额减少双阶段核销操作指南.md](file:///workspace/%E6%A0%B8%E9%94%80%E6%89%A7%E8%A1%8C%E7%AE%A1%E7%90%86_%E8%A1%A5%E5%85%85%E5%8D%8F%E8%AE%AE%E9%87%91%E9%A2%9D%E5%87%8F%E5%B0%91%E5%8F%8C%E9%98%B6%E6%AE%B5%E6%A0%B8%E9%94%80%E6%93%8D%E4%BD%9C%E6%8C%87%E5%8D%97.md)

### 3.2 后端目录（django_backend）

- 工程入口：[/workspace/django_backend/manage.py](file:///workspace/django_backend/manage.py)
- 配置：[/workspace/django_backend/config](file:///workspace/django_backend/config)
  - 路由聚合：[urls.py](file:///workspace/django_backend/config/urls.py#L10-L25)
  - 全局配置：[settings.py](file:///workspace/django_backend/config/settings.py)
- 业务应用：[/workspace/django_backend/apps](file:///workspace/django_backend/apps)
  - authentication：JWT 登录/登出/注册/刷新
  - users：用户管理（自定义 User）
  - roles：角色 + 用户/角色关联 + 角色/权限关联
  - permissions：权限树（menu/button/api 三类）
  - common：统一响应、分页等
  - finance_app：资金核销核心域
  - project_management：项目管理与 OA 对接
- 启动脚本：[/workspace/django_backend/start.sh](file:///workspace/django_backend/start.sh)、[/workspace/django_backend/start.bat](file:///workspace/django_backend/start.bat)

### 3.3 前端目录（src）

- 入口：[main.js](file:///workspace/src/main.js#L1-L73)
- 路由/权限守卫：[router/index.js](file:///workspace/src/router/index.js#L36-L447)
- API 层（Axios 实例 + 各业务 API）：[/workspace/src/api](file:///workspace/src/api)
- 状态管理：[/workspace/src/stores](file:///workspace/src/stores)
- 业务页面：[/workspace/src/views](file:///workspace/src/views)
- 通用组件：[/workspace/src/components](file:///workspace/src/components)

## 4. 后端模块说明（Django Apps）

### 4.1 common（统一规范层）

- 统一响应格式：`APIResponse.success/error/...`（见 [response.py](file:///workspace/django_backend/apps/common/response.py#L1-L52)）
- 统一分页格式：`StandardResultsSetPagination`（见 [pagination.py](file:///workspace/django_backend/apps/common/pagination.py#L1-L26)）
- 基础模型与状态枚举：`BaseModel`、`StatusChoices`（见 [models.py](file:///workspace/django_backend/apps/common/models.py#L1-L23)）

### 4.2 authentication（JWT 认证）

后端入口：`/api/auth/*`（见 [config/urls.py](file:///workspace/django_backend/config/urls.py#L18-L24)）

关键函数：

- `login_view()`：校验凭证、签发 access/refresh token（见 [views.py](file:///workspace/django_backend/apps/authentication/views.py#L16-L48)）
- `refresh_token_view()`：刷新 access token（见 [views.py](file:///workspace/django_backend/apps/authentication/views.py#L126-L141)）
- `user_info_view()`：返回当前用户信息（含角色/权限聚合字段由 serializer 提供）（见 [views.py](file:///workspace/django_backend/apps/authentication/views.py#L66-L71)）

前端对应：

- 登录：`authAPI.login()`（见 [auth.js](file:///workspace/src/api/auth.js#L17-L35)）→ `POST /api/auth/login/`
- 刷新：Axios 401 拦截自动刷新（见 [api/index.js](file:///workspace/src/api/index.js#L126-L160)）

### 4.3 users / roles / permissions（RBAC 权限体系）

数据模型（核心）：

- 用户：`class User(AbstractUser)`，以 email 作为登录标识，并提供 `permission_codes` 聚合（见 [users/models.py](file:///workspace/django_backend/apps/users/models.py#L7-L62)）
- 角色：`Role`、`UserRole`、`RolePermission`（见 [roles/models.py](file:///workspace/django_backend/apps/roles/models.py#L5-L75)）
- 权限：`Permission`（menu/button/api）、支持父子树结构（见 [permissions/models.py](file:///workspace/django_backend/apps/permissions/models.py#L5-L80)）

接口（DRF ViewSet）：

- 用户管理：`UserViewSet`（见 [users/views.py](file:///workspace/django_backend/apps/users/views.py#L18-L169)）
- 角色管理：`RoleViewSet`（见 [roles/views.py](file:///workspace/django_backend/apps/roles/views.py#L17-L158)）
- 权限管理：`PermissionViewSet`（含 `tree/menu_tree/children` 等扩展动作）（见 [permissions/views.py](file:///workspace/django_backend/apps/permissions/views.py#L18-L150)）

前端路由守卫（把 RBAC 落到页面级访问控制）：

- 路由 `meta.permissions` 与 `hasPermission()` 校验（见 [router/index.js](file:///workspace/src/router/index.js#L317-L347)）
- `beforeEach`：无 token 初始化用户、未登录跳转登录、无权限跳转 403（见 [router/index.js](file:///workspace/src/router/index.js#L363-L417)）

### 4.4 finance_app（资金核销核心域）

后端入口：`/api/finance/*`（见 [config/urls.py](file:///workspace/django_backend/config/urls.py#L22-L24)）

路由组成：

- 大量业务接口以 `DefaultRouter + ViewSet` 注册（见 [finance_app/urls.py](file:///workspace/django_backend/apps/finance_app/urls.py#L8-L39)）
- 合同查询为独立 APIView：
  - `GET /api/finance/contracts/`：OA 合同列表（过滤本地已终止合同）（见 [views.py](file:///workspace/django_backend/apps/finance_app/views.py#L85-L169)）
  - `GET /api/finance/contracts/<contract_id>/`：OA 合同详情，必要时落库 `SalesContract`（见 [views.py](file:///workspace/django_backend/apps/finance_app/views.py#L180-L217)）

核心模型（节选）：

- `SalesContract`：本地合同状态与核销状态（见 [models.py](file:///workspace/django_backend/apps/finance_app/models.py#L32-L65)）
- `SalesDelivery`：发货批次与金额（见 [models.py](file:///workspace/django_backend/apps/finance_app/models.py#L96-L129)）
- `Payment`：到款（多类型：预付款/备料/到货/验收/质保）（见 [models.py](file:///workspace/django_backend/apps/finance_app/models.py#L131-L174)）
- `WriteOff`/`WriteOffItem`：核销记录与核销明细（见 [models.py](file:///workspace/django_backend/apps/finance_app/models.py#L176-L259)）

服务层（复杂业务规则下沉点）：

- 双阶段核销：`TwoStageWriteOffService.check_and_process_writeoff_on_delivery()`（见 [two_stage_writeoff_service.py](file:///workspace/django_backend/apps/finance_app/services/two_stage_writeoff_service.py#L21-L213)）
  - 语义：当补充协议导致合同金额减少，且在补充协议生效后**第一次发货**时：
    - 阶段 1：按预付款比例（默认 10% 或配置）对“本次发货金额”做正常核销
    - 阶段 2：对超额预付款按“到货款→验收款→质保金”优先级分配并生成核销记录
- 核销优先级：`WriteOffPriorityService.calculate_writeoff_priority_with_material()`（见 [writeoff_priority_service.py](file:///workspace/django_backend/apps/finance_app/services/writeoff_priority_service.py#L109-L253)）
- 数据校验：`ValidationService.validate_prepayment_writeoff()`（见 [validation_service.py](file:///workspace/django_backend/apps/finance_app/services/validation_service.py#L103-L178)）

服务层如何被触发（关键调用链）：

- 合同变更金额减少的手动触发入口：`ContractAmendmentViewSet.trigger_decrease_writeoff`（见 [finance_app/views.py](file:///workspace/django_backend/apps/finance_app/views.py#L3549-L3592)）
- 预付款核销创建时的数据校验与优先级设置：`PrepaymentWriteOffViewSet.perform_create`（见 [finance_app/views.py](file:///workspace/django_backend/apps/finance_app/views.py#L3699-L3717)）

前端对应页面与 API：

- 页面路由入口（资金核销菜单）：见 [router/index.js](file:///workspace/src/router/index.js#L109-L216)
- API 封装集中在 [fund.js](file:///workspace/src/api/fund.js)（注意：文件内存在调试输出与部分 mock 数据）

### 4.5 project_management（项目管理与 OA 对接）

后端入口：`/api/project_management/*`（见 [config/urls.py](file:///workspace/django_backend/config/urls.py#L23-L25)）

典型接口与职责（节选）：

- 本地项目新增：`Addxm.post()`（见 [project_management/views.py](file:///workspace/django_backend/apps/project_management/views.py#L35-L83)）
- 本地项目与 OA 项目绑定：`xm_binding.post()`（见 [project_management/views.py](file:///workspace/django_backend/apps/project_management/views.py#L85-L111)）
- OA 合同检索（销售/采购）：`serachysht.post()` / `serachyfht.post()`（见 [project_management/views.py](file:///workspace/django_backend/apps/project_management/views.py#L191-L257)）
- 路由聚合：见 [project_management/urls.py](file:///workspace/django_backend/apps/project_management/urls.py#L10-L32)

前端 API 封装：见 [project.js](file:///workspace/src/api/project.js)（与后端路径一一对应，如 `/project_management/Addxm/`、`/project_management/xm_binding/` 等）

## 5. 前端模块说明（Vue SPA）

### 5.1 应用启动与用户态恢复

- 应用挂载与插件注册：见 [main.js](file:///workspace/src/main.js#L1-L73)
- 启动后立即恢复用户态：`userStore.initUser()`（见 [main.js](file:///workspace/src/main.js#L71-L73)）

### 5.2 路由、菜单与权限

关键路由（业务入口）：

- `/login`：登录（见 [router/index.js](file:///workspace/src/router/index.js#L39-L48)）
- `/fund-verification/*`：资金核销域（应收/到款/核销记录/合同结算/合同变更/核销执行/补交）（见 [router/index.js](file:///workspace/src/router/index.js#L109-L216)）
- `/project-management/*`：项目管理域（项目核算/销售绑定/采购绑定/客户汇总）（见 [router/index.js](file:///workspace/src/router/index.js#L217-L277)）
- `/system/*`：系统管理（用户/角色/权限）（见 [router/index.js](file:///workspace/src/router/index.js#L60-L108)）

权限落地方式：

- 路由 `meta.permissions` + Pinia 中 `userStore.hasAnyPermission()`（见 [router/index.js](file:///workspace/src/router/index.js#L339-L345)）
- 未授权统一跳转 403（见 [router/index.js](file:///workspace/src/router/index.js#L401-L407)）

### 5.3 API 层：Axios 实例、拦截器与 token 刷新

- Axios 实例与 baseURL：见 [api/index.js](file:///workspace/src/api/index.js#L8-L21)
- 请求拦截器：自动注入 `Authorization: Bearer <token>`（见 [api/index.js](file:///workspace/src/api/index.js#L84-L103)）
- 响应拦截器：
  - 401 自动刷新 token + 请求队列重放（见 [api/index.js](file:///workspace/src/api/index.js#L126-L160)）
  - 网络/超时自动重试（见 [api/index.js](file:///workspace/src/api/index.js#L162-L171)）

### 5.4 状态管理：user store（认证/权限）

- 登录：`login(email, password)`（见 [stores/user.js](file:///workspace/src/stores/user.js#L49-L84)）
- 初始化：`initUser()`（本地 token 恢复 + validateToken + 刷新用户信息）（见 [stores/user.js](file:///workspace/src/stores/user.js#L126-L169)）
- 权限判断：`hasPermission(permission)`（见 [stores/user.js](file:///workspace/src/stores/user.js#L199-L213)）

## 6. 关键业务流程（从入口到落库）

### 6.1 登录与鉴权（JWT）

1) 前端登录页提交邮箱/密码  
2) `authAPI.login()` → `POST /api/auth/login/`（见 [auth.js](file:///workspace/src/api/auth.js#L17-L35) ↔ [authentication/views.py](file:///workspace/django_backend/apps/authentication/views.py#L16-L48)）  
3) 后端签发 access/refresh，前端写入 localStorage  
4) 后续请求由 Axios 拦截器自动带上 Bearer token（见 [api/index.js](file:///workspace/src/api/index.js#L84-L103)）  
5) access 过期时自动刷新并重放请求（见 [api/index.js](file:///workspace/src/api/index.js#L126-L160)）

### 6.2 OA 合同列表与本地状态联动过滤

- `GET /api/finance/contracts/`：从 OA 表查询合同列表  
- 同时读取本地 `SalesContract.status='1'`（终止）集合进行过滤  
对应实现：见 [finance_app/views.py](file:///workspace/django_backend/apps/finance_app/views.py#L85-L169)

### 6.3 金额减少补充协议：双阶段核销

手动触发入口：`POST /api/finance/contract-amendments/<id>/trigger_decrease_writeoff/`（见 [finance_app/views.py](file:///workspace/django_backend/apps/finance_app/views.py#L3549-L3592)）

核心执行：`TwoStageWriteOffService.check_and_process_writeoff_on_delivery()`（见 [two_stage_writeoff_service.py](file:///workspace/django_backend/apps/finance_app/services/two_stage_writeoff_service.py#L37-L91)）

- 阶段 1：按预付款比例核销“本次发货金额”的一部分（见 [two_stage_writeoff_service.py](file:///workspace/django_backend/apps/finance_app/services/two_stage_writeoff_service.py#L214-L261)）
- 阶段 2：对“超额预付款”按优先级分配到到货/验收/质保并创建核销记录（见 [two_stage_writeoff_service.py](file:///workspace/django_backend/apps/finance_app/services/two_stage_writeoff_service.py#L263-L331)、[writeoff_priority_service.py](file:///workspace/django_backend/apps/finance_app/services/writeoff_priority_service.py#L109-L253)）

### 6.4 金额增加补充协议：补交管理

在合同变更处理逻辑中，当金额增加导致需要新增预付款时，会创建/更新补交记录 `SupplementaryPayment`（见 [finance_app/views.py](file:///workspace/django_backend/apps/finance_app/views.py#L3500-L3544)）

## 7. 依赖关系与边界（代码级）

### 7.1 Django Apps 依赖（简化）

```mermaid
flowchart TB
  common --> users
  common --> roles
  common --> permissions
  users --> roles
  roles --> permissions
  users --> finance
  finance --> common
  project --> common
```

- `roles.Role.users` 通过 `UserRole` 关联 `users.User`（见 [roles/models.py](file:///workspace/django_backend/apps/roles/models.py#L13-L18)）
- `roles.Role.permissions` 通过 `RolePermission` 关联 `permissions.Permission`（见 [roles/models.py](file:///workspace/django_backend/apps/roles/models.py#L19-L24)）
- `users.User.permission_codes` 聚合来自 Role→Permission（见 [users/models.py](file:///workspace/django_backend/apps/users/models.py#L56-L62)）

### 7.2 前端模块依赖（简化）

- `src/api/*` 依赖 `src/api/index.js` 的 Axios 实例与拦截器
- `src/router/index.js` 依赖 `src/stores/user.js` 进行权限判断
- `src/views/*` 依赖对应的 `src/api/*.js` 与 `src/components/*`

## 8. 如何运行项目（开发/构建）

### 8.1 前端（Vue）

- 安装依赖：

```bash
npm install
```

- 开发启动：

```bash
npm run dev
```

- 构建：

```bash
npm run build
```

- 常见问题：
  - 若提示 `vite: Permission denied`，通常是 `node_modules/.bin/vite` 可执行权限异常或依赖安装方式导致；建议优先执行 `rm -rf node_modules && npm ci` 重新安装，或临时 `chmod +x node_modules/.bin/vite` 后重试。

- API 地址配置：
  - 默认：`VITE_API_BASE_URL=http://127.0.0.1:8000`（见 [.env.development](file:///workspace/.env.development#L1-L2)）

### 8.2 后端（Django）

后端可直接使用提供的启动脚本（会安装依赖、迁移数据库、初始化数据并启动服务）：

- Linux/Mac：见 [start.sh](file:///workspace/django_backend/start.sh#L87-L161)

```bash
cd django_backend
./start.sh
```

- Windows：见 [start.bat](file:///workspace/django_backend/start.bat)

API 文档：

- Swagger UI：`http://127.0.0.1:8000/api/docs/`（见 [config/urls.py](file:///workspace/django_backend/config/urls.py#L13-L16)）

## 9. 现实工程注意事项（对二次开发很关键）

### 9.1 配置与安全

- 后端 [settings.py](file:///workspace/django_backend/config/settings.py) 当前存在硬编码 `SECRET_KEY` 与数据库账号密码；建议迁移到 `.env` / 环境变量，并避免提交到仓库。
- 前端 [fund.js](file:///workspace/src/api/fund.js) 与部分 API 文件存在 `console.log` 调试输出与 mock 数据；上线前建议统一清理/收敛日志与 mock。

### 9.2 文档与实现的差异（以代码为准）

- 后端 README 声称数据库为 PostgreSQL（见 [django_backend/README.md](file:///workspace/django_backend/README.md#L16-L24)），但实际 `settings.py` 为 SQL Server/Oracle 多连接（见 [settings.py](file:///workspace/django_backend/config/settings.py#L74-L111)）。
- 前端 `authAPI` 中存在“邮箱验证码”等接口封装（见 [auth.js](file:///workspace/src/api/auth.js#L106-L197)），但后端 `authentication/views.py` 暂未实现对应路由；若要启用需补齐后端实现或删除前端未用代码。

## 10. 建议的阅读顺序（新同学上手路线）

1) 跑通系统：前端 `npm run dev` + 后端 `./start.sh`  
2) 认证链路：前端 [auth.js](file:///workspace/src/api/auth.js) → 后端 [authentication/views.py](file:///workspace/django_backend/apps/authentication/views.py)  
3) RBAC：后端 `users/roles/permissions` 三个 app 的模型与 viewset  
4) 核销域：从 [finance_app/urls.py](file:///workspace/django_backend/apps/finance_app/urls.py) 找入口 → 再到 [finance_app/views.py](file:///workspace/django_backend/apps/finance_app/views.py) 找实现 → 最后追到 `services/*` 的业务规则  
5) 项目管理域：前端 [project.js](file:///workspace/src/api/project.js) ↔ 后端 [project_management/views.py](file:///workspace/django_backend/apps/project_management/views.py)
