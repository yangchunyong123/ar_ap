from django.db import models
from apps.common.models import BaseModel, StatusChoices


class PermissionType(models.TextChoices):
    """权限类型"""
    MENU = 'menu', '菜单'
    BUTTON = 'button', '按钮'
    API = 'api', 'API接口'


class Permission(BaseModel):
    """权限模型"""
    name = models.CharField('权限名称', max_length=100)
    code = models.CharField('权限代码', max_length=100, unique=True)
    type = models.CharField('权限类型', max_length=20, choices=PermissionType.choices, default=PermissionType.MENU)
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        verbose_name='父级权限'
    )
    description = models.TextField('权限描述', blank=True)
    status = models.CharField('状态', max_length=20, choices=StatusChoices.choices, default=StatusChoices.ACTIVE)
    sort_order = models.IntegerField('排序', default=0)
    
    # 菜单相关字段
    path = models.CharField('路由路径', max_length=200, blank=True, help_text='菜单类型权限的路由路径')
    icon = models.CharField('图标', max_length=100, blank=True, help_text='菜单图标')
    
    # API相关字段
    method = models.CharField('请求方法', max_length=10, blank=True, help_text='API权限的请求方法')
    url_pattern = models.CharField('URL模式', max_length=200, blank=True, help_text='API权限的URL模式')
    
    class Meta:
        db_table = 'permissions'
        verbose_name = '权限'
        verbose_name_plural = '权限'
        ordering = ['sort_order', '-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.code})"
    
    @property
    def level(self):
        """获取权限层级"""
        level = 0
        parent = self.parent
        while parent:
            level += 1
            parent = parent.parent
        return level
    
    @property
    def full_path(self):
        """获取完整路径"""
        paths = []
        current = self
        while current:
            paths.append(current.name)
            current = current.parent
        return ' > '.join(reversed(paths))
    
    def get_children(self, include_inactive=False):
        """获取子权限"""
        queryset = self.children.all()
        if not include_inactive:
            queryset = queryset.filter(status=StatusChoices.ACTIVE)
        return queryset.order_by('sort_order')
    
    def get_descendants(self, include_inactive=False):
        """获取所有后代权限"""
        descendants = []
        children = self.get_children(include_inactive)
        for child in children:
            descendants.append(child)
            descendants.extend(child.get_descendants(include_inactive))
        return descendants
