from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from apps.common.models import BaseModel, StatusChoices


class User(AbstractUser):
    """用户模型"""
    user_id = models.CharField('用户ID', max_length=20, unique=True, blank=True)
    email = models.EmailField('邮箱', unique=True)
    phone = models.CharField('手机号', max_length=20, blank=True, null=True)
    avatar = models.ImageField('头像', upload_to='avatars/', blank=True, null=True)
    status = models.CharField('状态', max_length=20, choices=StatusChoices.choices, default=StatusChoices.ACTIVE)
    last_login_ip = models.GenericIPAddressField('最后登录IP', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', default=timezone.now)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    is_active = models.BooleanField('是否激活', default=True)
    
    # 移除username字段的唯一约束，使用email作为主要标识
    username = models.CharField('用户名', max_length=150, blank=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    class Meta:
        db_table = 'users'
        verbose_name = '用户'
        verbose_name_plural = '用户'
        ordering = ['-created_at']
    
    def save(self, *args, **kwargs):
        # 自动生成用户ID
        if not self.user_id:
            last_user = User.objects.filter(user_id__startswith='U').order_by('-user_id').first()
            if last_user and last_user.user_id:
                last_num = int(last_user.user_id[1:])
                self.user_id = f'U{str(last_num + 1).zfill(3)}'
            else:
                self.user_id = 'U001'
        super().save(*args, **kwargs)
    
    def soft_delete(self):
        """软删除用户"""
        self.is_active = False
        self.save()
    
    def __str__(self):
        return f"{self.username} ({self.email})"
    
    @property
    def role_names(self):
        """获取用户角色名称列表"""
        return [role.name for role in self.roles.filter(status=StatusChoices.ACTIVE)]
    
    @property
    def permission_codes(self):
        """获取用户权限代码列表"""
        permissions = set()
        for role in self.roles.filter(status=StatusChoices.ACTIVE):
            for permission in role.permissions.filter(status=StatusChoices.ACTIVE):
                permissions.add(permission.code)
        return list(permissions)
