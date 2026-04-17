from django.db import models
from django.utils import timezone


class BaseModel(models.Model):
    """基础模型类"""
    created_at = models.DateTimeField('创建时间', default=timezone.now)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    is_active = models.BooleanField('是否激活', default=True)
    
    class Meta:
        abstract = True
        
    def soft_delete(self):
        """软删除"""
        self.is_active = False
        self.save()


class StatusChoices(models.TextChoices):
    """状态选择"""
    ACTIVE = 'active', '启用'
    INACTIVE = 'inactive', '禁用'
