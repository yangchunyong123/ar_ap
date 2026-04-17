from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from apps.users.models import User
from apps.roles.models import Role, UserRole, RolePermission
from apps.permissions.models import Permission, PermissionType


class Command(BaseCommand):
    """
    初始化系统数据命令
    创建默认的权限、角色和管理员用户
    """
    help = '初始化系统数据，包括权限、角色和管理员用户'

    def handle(self, *args, **options):
        """执行初始化数据"""
        try:
            self.create_permissions()
            self.create_roles()
            self.create_admin_user()
            self.stdout.write(
                self.style.SUCCESS('系统数据初始化完成！')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'初始化失败: {e}')
            )

    def create_permissions(self):
        """创建权限数据"""
        self.stdout.write('创建权限数据...')
        
        # 检查是否已存在权限
        if Permission.objects.exists():
            self.stdout.write('权限数据已存在，跳过创建')
            return
        
        # 仪表盘权限
        Permission.objects.create(
            name="仪表盘",
            code="dashboard",
            type=PermissionType.MENU,
            path="/dashboard",
            icon="DashboardOutlined",
            sort_order=0
        )
        
        # 系统管理权限
        system_menu = Permission.objects.create(
            name="系统管理",
            code="system",
            type=PermissionType.MENU,
            path="/system",
            icon="SettingOutlined",
            sort_order=1
        )
        
        # 用户管理权限
        user_menu = Permission.objects.create(
            name="用户管理",
            code="system:user",
            type=PermissionType.MENU,
            parent=system_menu,
            path="/system/users",
            icon="UserOutlined",
            sort_order=1
        )
        
        Permission.objects.create(
            name="用户查看",
            code="system:user:view",
            type=PermissionType.BUTTON,
            parent=user_menu,
            sort_order=1
        )
        
        Permission.objects.create(
            name="用户新增",
            code="system:user:add",
            type=PermissionType.BUTTON,
            parent=user_menu,
            sort_order=2
        )
        
        Permission.objects.create(
            name="用户编辑",
            code="system:user:edit",
            type=PermissionType.BUTTON,
            parent=user_menu,
            sort_order=3
        )
        
        Permission.objects.create(
            name="用户删除",
            code="system:user:delete",
            type=PermissionType.BUTTON,
            parent=user_menu,
            sort_order=4
        )
        
        # 角色管理权限
        role_menu = Permission.objects.create(
            name="角色管理",
            code="system:role",
            type=PermissionType.MENU,
            parent=system_menu,
            path="/system/roles",
            icon="SafetyOutlined",
            sort_order=2
        )
        
        Permission.objects.create(
            name="角色查看",
            code="system:role:view",
            type=PermissionType.BUTTON,
            parent=role_menu,
            sort_order=1
        )
        
        Permission.objects.create(
            name="角色新增",
            code="system:role:add",
            type=PermissionType.BUTTON,
            parent=role_menu,
            sort_order=2
        )
        
        Permission.objects.create(
            name="角色编辑",
            code="system:role:edit",
            type=PermissionType.BUTTON,
            parent=role_menu,
            sort_order=3
        )
        
        Permission.objects.create(
            name="角色删除",
            code="system:role:delete",
            type=PermissionType.BUTTON,
            parent=role_menu,
            sort_order=4
        )
        
        # 权限管理权限
        permission_menu = Permission.objects.create(
            name="权限管理",
            code="system:permission",
            type=PermissionType.MENU,
            parent=system_menu,
            path="/system/permissions",
            icon="SafetyCertificateOutlined",
            sort_order=3
        )
        
        Permission.objects.create(
            name="权限查看",
            code="system:permission:view",
            type=PermissionType.BUTTON,
            parent=permission_menu,
            sort_order=1
        )
        
        Permission.objects.create(
            name="权限新增",
            code="system:permission:add",
            type=PermissionType.BUTTON,
            parent=permission_menu,
            sort_order=2
        )
        
        Permission.objects.create(
            name="权限编辑",
            code="system:permission:edit",
            type=PermissionType.BUTTON,
            parent=permission_menu,
            sort_order=3
        )
        
        Permission.objects.create(
            name="权限删除",
            code="system:permission:delete",
            type=PermissionType.BUTTON,
            parent=permission_menu,
            sort_order=4
        )
        
        # 资金核销模块权限
        fund_menu = Permission.objects.create(
            name="资金核销",
            code="fund",
            type=PermissionType.MENU,
            parent=None,
            path="/fund",
            icon="AccountBookOutlined",
            sort_order=2
        )
        
        # 应收账款管理
        receivable_menu = Permission.objects.create(
            name="应收账款",
            code="fund:receivable",
            type=PermissionType.MENU,
            parent=fund_menu,
            path="/fund/receivable",
            icon="MoneyCollectOutlined",
            sort_order=1
        )
        
        Permission.objects.create(
            name="应收查看",
            code="fund:receivable:view",
            type=PermissionType.BUTTON,
            parent=receivable_menu,
            sort_order=1
        )
        
        Permission.objects.create(
            name="应收新增",
            code="fund:receivable:add",
            type=PermissionType.BUTTON,
            parent=receivable_menu,
            sort_order=2
        )
        
        Permission.objects.create(
            name="应收编辑",
            code="fund:receivable:edit",
            type=PermissionType.BUTTON,
            parent=receivable_menu,
            sort_order=3
        )
        
        Permission.objects.create(
            name="应收删除",
            code="fund:receivable:delete",
            type=PermissionType.BUTTON,
            parent=receivable_menu,
            sort_order=4
        )
        
        # 到账金额管理
        arrival_menu = Permission.objects.create(
            name="到账金额",
            code="fund:arrival",
            type=PermissionType.MENU,
            parent=fund_menu,
            path="/fund/arrival",
            icon="DollarCircleOutlined",
            sort_order=2
        )
        
        Permission.objects.create(
            name="到账查看",
            code="fund:arrival:view",
            type=PermissionType.BUTTON,
            parent=arrival_menu,
            sort_order=1
        )
        
        Permission.objects.create(
            name="到账新增",
            code="fund:arrival:add",
            type=PermissionType.BUTTON,
            parent=arrival_menu,
            sort_order=2
        )
        
        Permission.objects.create(
            name="到账编辑",
            code="fund:arrival:edit",
            type=PermissionType.BUTTON,
            parent=arrival_menu,
            sort_order=3
        )
        
        Permission.objects.create(
            name="到账删除",
            code="fund:arrival:delete",
            type=PermissionType.BUTTON,
            parent=arrival_menu,
            sort_order=4
        )
        
        # 核销记录管理
        verification_menu = Permission.objects.create(
            name="核销记录",
            code="fund:verification",
            type=PermissionType.MENU,
            parent=fund_menu,
            path="/fund/verification",
            icon="ReconciliationOutlined",
            sort_order=3
        )
        
        Permission.objects.create(
            name="核销查看",
            code="fund:verification:view",
            type=PermissionType.BUTTON,
            parent=verification_menu,
            sort_order=1
        )
        
        Permission.objects.create(
            name="核销新增",
            code="fund:verification:add",
            type=PermissionType.BUTTON,
            parent=verification_menu,
            sort_order=2
        )
        
        Permission.objects.create(
            name="核销编辑",
            code="fund:verification:edit",
            type=PermissionType.BUTTON,
            parent=verification_menu,
            sort_order=3
        )
        
        Permission.objects.create(
            name="核销删除",
            code="fund:verification:delete",
            type=PermissionType.BUTTON,
            parent=verification_menu,
            sort_order=4
        )
        
        # 客户汇总管理
        customer_menu = Permission.objects.create(
            name="客户汇总",
            code="fund:customer",
            type=PermissionType.MENU,
            parent=fund_menu,
            path="/fund/customer",
            icon="TeamOutlined",
            sort_order=4
        )
        
        Permission.objects.create(
            name="客户查看",
            code="fund:customer:view",
            type=PermissionType.BUTTON,
            parent=customer_menu,
            sort_order=1
        )
        
        Permission.objects.create(
            name="客户导出",
            code="fund:customer:export",
            type=PermissionType.BUTTON,
            parent=customer_menu,
            sort_order=2
        )
        
        # 合同终止结算
        settlement_menu = Permission.objects.create(
            name="合同终止结算",
            code="fund:settlement",
            type=PermissionType.MENU,
            parent=fund_menu,
            path="/fund/contract-settlement",
            icon="CalculatorOutlined",
            sort_order=5
        )
        
        Permission.objects.create(
            name="结算查看",
            code="fund:settlement:view",
            type=PermissionType.BUTTON,
            parent=settlement_menu,
            sort_order=1
        )
        
        Permission.objects.create(
            name="结算新增",
            code="fund:settlement:add",
            type=PermissionType.BUTTON,
            parent=settlement_menu,
            sort_order=2
        )
        
        Permission.objects.create(
            name="结算编辑",
            code="fund:settlement:edit",
            type=PermissionType.BUTTON,
            parent=settlement_menu,
            sort_order=3
        )
        
        Permission.objects.create(
            name="结算删除",
            code="fund:settlement:delete",
            type=PermissionType.BUTTON,
            parent=settlement_menu,
            sort_order=4
        )
        
        # 合同变更管理
        amendment_menu = Permission.objects.create(
            name="合同变更管理",
            code="fund:amendment",
            type=PermissionType.MENU,
            parent=fund_menu,
            path="/fund/contract-amendment",
            icon="EditOutlined",
            sort_order=6
        )
        
        Permission.objects.create(
            name="变更查看",
            code="fund:amendment:view",
            type=PermissionType.BUTTON,
            parent=amendment_menu,
            sort_order=1
        )
        
        Permission.objects.create(
            name="变更新增",
            code="fund:amendment:add",
            type=PermissionType.BUTTON,
            parent=amendment_menu,
            sort_order=2
        )
        
        Permission.objects.create(
            name="变更编辑",
            code="fund:amendment:edit",
            type=PermissionType.BUTTON,
            parent=amendment_menu,
            sort_order=3
        )
        
        Permission.objects.create(
            name="变更删除",
            code="fund:amendment:delete",
            type=PermissionType.BUTTON,
            parent=amendment_menu,
            sort_order=4
        )
        
        # 核销执行管理
        writeoff_menu = Permission.objects.create(
            name="核销执行管理",
            code="fund:writeoff",
            type=PermissionType.MENU,
            parent=fund_menu,
            path="/fund/prepayment-writeoff",
            icon="CheckCircleOutlined",
            sort_order=7
        )
        
        Permission.objects.create(
            name="核销执行查看",
            code="fund:writeoff:view",
            type=PermissionType.BUTTON,
            parent=writeoff_menu,
            sort_order=1
        )
        
        Permission.objects.create(
            name="核销执行新增",
            code="fund:writeoff:add",
            type=PermissionType.BUTTON,
            parent=writeoff_menu,
            sort_order=2
        )
        
        Permission.objects.create(
            name="核销执行编辑",
            code="fund:writeoff:edit",
            type=PermissionType.BUTTON,
            parent=writeoff_menu,
            sort_order=3
        )
        
        Permission.objects.create(
            name="核销执行删除",
            code="fund:writeoff:delete",
            type=PermissionType.BUTTON,
            parent=writeoff_menu,
            sort_order=4
        )
        
        # 补交管理
        supplement_menu = Permission.objects.create(
            name="补交管理",
            code="fund:supplement",
            type=PermissionType.MENU,
            parent=fund_menu,
            path="/fund/supplementary-payment",
            icon="PlusCircleOutlined",
            sort_order=8
        )
        
        Permission.objects.create(
            name="补交查看",
            code="fund:supplement:view",
            type=PermissionType.BUTTON,
            parent=supplement_menu,
            sort_order=1
        )
        
        Permission.objects.create(
            name="补交新增",
            code="fund:supplement:add",
            type=PermissionType.BUTTON,
            parent=supplement_menu,
            sort_order=2
        )
        
        Permission.objects.create(
            name="补交编辑",
            code="fund:supplement:edit",
            type=PermissionType.BUTTON,
            parent=supplement_menu,
            sort_order=3
        )
        
        Permission.objects.create(
            name="补交删除",
            code="fund:supplement:delete",
            type=PermissionType.BUTTON,
            parent=supplement_menu,
            sort_order=4
        )
        
        # 项目管理模块权限
        project_menu = Permission.objects.create(
            name="项目管理",
            code="project",
            type=PermissionType.MENU,
            parent=None,
            path="/project",
            icon="ProjectOutlined",
            sort_order=3
        )
        
        # 销售项目绑定
        sales_binding_menu = Permission.objects.create(
            name="销售项目绑定",
            code="project:sales_binding",
            type=PermissionType.MENU,
            parent=project_menu,
            path="/project/sales-binding",
            icon="LinkOutlined",
            sort_order=1
        )
        
        Permission.objects.create(
            name="销售绑定查看",
            code="project:sales_binding:view",
            type=PermissionType.BUTTON,
            parent=sales_binding_menu,
            sort_order=1
        )
        
        Permission.objects.create(
            name="销售绑定新增",
            code="project:sales_binding:add",
            type=PermissionType.BUTTON,
            parent=sales_binding_menu,
            sort_order=2
        )
        
        Permission.objects.create(
            name="销售绑定编辑",
            code="project:sales_binding:edit",
            type=PermissionType.BUTTON,
            parent=sales_binding_menu,
            sort_order=3
        )
        
        Permission.objects.create(
            name="销售绑定删除",
            code="project:sales_binding:delete",
            type=PermissionType.BUTTON,
            parent=sales_binding_menu,
            sort_order=4
        )
        
        # 采购项目绑定
        purchase_binding_menu = Permission.objects.create(
            name="采购项目绑定",
            code="project:purchase_binding",
            type=PermissionType.MENU,
            parent=project_menu,
            path="/project/purchase-binding",
            icon="ShoppingOutlined",
            sort_order=2
        )
        
        Permission.objects.create(
            name="采购绑定查看",
            code="project:purchase_binding:view",
            type=PermissionType.BUTTON,
            parent=purchase_binding_menu,
            sort_order=1
        )
        
        Permission.objects.create(
            name="采购绑定新增",
            code="project:purchase_binding:add",
            type=PermissionType.BUTTON,
            parent=purchase_binding_menu,
            sort_order=2
        )
        
        Permission.objects.create(
            name="采购绑定编辑",
            code="project:purchase_binding:edit",
            type=PermissionType.BUTTON,
            parent=purchase_binding_menu,
            sort_order=3
        )
        
        Permission.objects.create(
            name="采购绑定删除",
            code="project:purchase_binding:delete",
            type=PermissionType.BUTTON,
            parent=purchase_binding_menu,
            sort_order=4
        )
        
        self.stdout.write('权限数据创建完成')

    def create_roles(self):
        """创建角色数据"""
        self.stdout.write('创建角色数据...')
        
        # 检查是否已存在角色
        if Role.objects.exists():
            self.stdout.write('角色数据已存在，跳过创建')
            return
        
        # 超级管理员角色
        super_admin = Role.objects.create(
            name="超级管理员",
            code="SUPER_ADMIN",
            description="拥有系统所有权限的超级管理员"
        )
        
        # 为超级管理员分配所有权限
        all_permissions = Permission.objects.all()
        for permission in all_permissions:
            RolePermission.objects.create(role=super_admin, permission=permission)
        
        # 普通管理员角色
        admin = Role.objects.create(
            name="管理员",
            code="ADMIN",
            description="拥有大部分管理权限的管理员"
        )
        
        # 为管理员分配部分权限（除了删除权限）
        admin_permissions = Permission.objects.exclude(code__endswith=':delete')
        for permission in admin_permissions:
            RolePermission.objects.create(role=admin, permission=permission)
        
        # 普通用户角色
        user_role = Role.objects.create(
            name="普通用户",
            code="USER",
            description="只能查看基本信息的普通用户"
        )
        
        # 为普通用户分配查看权限
        user_permissions = Permission.objects.filter(
            code__in=['dashboard', 'system:user:view', 'system:role:view']
        )
        for permission in user_permissions:
            RolePermission.objects.create(role=user_role, permission=permission)
        
        self.stdout.write('角色数据创建完成')

    def create_admin_user(self):
        """创建管理员用户"""
        self.stdout.write('创建管理员用户...')
        
        # 检查是否已存在管理员
        if User.objects.filter(email='admin@example.com').exists():
            self.stdout.write('管理员用户已存在，跳过创建')
            return
        
        # 创建超级管理员用户
        admin_user = User.objects.create(
            username='admin',
            email='admin@example.com',
            phone='13800138000',
            password=make_password('admin123'),
            is_active=True,
            is_staff=True,
            is_superuser=True,
            status="active"
        )
        
        # 为管理员分配超级管理员角色
        super_admin_role = Role.objects.get(code="SUPER_ADMIN")
        UserRole.objects.create(user=admin_user, role=super_admin_role)
        
        self.stdout.write('管理员用户创建完成')
        self.stdout.write('管理员登录信息:')
        self.stdout.write(f'邮箱: admin@example.com')
        self.stdout.write(f'密码: admin123')