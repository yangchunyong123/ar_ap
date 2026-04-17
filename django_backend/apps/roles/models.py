from django.db import models
from apps.common.models import BaseModel, StatusChoices


class Role(BaseModel):
    """角色模型"""
    name = models.CharField('角色名称', max_length=100, unique=True)
    code = models.CharField('角色代码', max_length=50, unique=True)
    description = models.TextField('角色描述', blank=True)
    status = models.CharField('状态', max_length=20, choices=StatusChoices.choices, default=StatusChoices.ACTIVE)
    
    # 多对多关系
    users = models.ManyToManyField(
        'users.User',
        through='UserRole',
        related_name='roles',
        verbose_name='用户'
    )
    permissions = models.ManyToManyField(
        'permissions.Permission',
        through='RolePermission',
        related_name='roles',
        verbose_name='权限'
    )
    
    class Meta:
        db_table = 'roles'
        verbose_name = '角色'
        verbose_name_plural = '角色'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
    
    @property
    def user_count(self):
        """获取角色下的用户数量"""
        return self.users.filter(is_active=True).count()
    
    @property
    def permission_codes(self):
        """获取角色权限代码列表"""
        return list(self.permissions.filter(
            status=StatusChoices.ACTIVE
        ).values_list('code', flat=True))


class UserRole(BaseModel):
    """用户角色关联模型"""
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, verbose_name='用户')
    role = models.ForeignKey(Role, on_delete=models.CASCADE, verbose_name='角色')
    
    class Meta:
        db_table = 'user_roles'
        verbose_name = '用户角色'
        verbose_name_plural = '用户角色'
        unique_together = ['user', 'role']
    
    def __str__(self):
        return f"{self.user.username} - {self.role.name}"


class RolePermission(BaseModel):
    """角色权限关联模型"""
    role = models.ForeignKey(Role, on_delete=models.CASCADE, verbose_name='角色')
    permission = models.ForeignKey('permissions.Permission', on_delete=models.CASCADE, verbose_name='权限')
    
    class Meta:
        db_table = 'role_permissions'
        verbose_name = '角色权限'
        verbose_name_plural = '角色权限'
        unique_together = ['role', 'permission']
    
    def __str__(self):
        return f"{self.role.name} - {self.permission.name}"
