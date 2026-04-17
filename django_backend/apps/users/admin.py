from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """用户管理后台"""
    list_display = ['user_id', 'username', 'email', 'status', 'created_at', 'last_login']
    list_filter = ['status', 'is_staff', 'is_superuser', 'created_at']
    search_fields = ['username', 'email', 'user_id']
    ordering = ['-created_at']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('扩展信息', {
            'fields': ('user_id', 'phone', 'avatar', 'status', 'last_login_ip')
        }),
    )
    
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('扩展信息', {
            'fields': ('email', 'phone', 'status')
        }),
    )
