from django.contrib import admin
from .models import Role, UserRole, RolePermission


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    """角色管理后台"""
    list_display = ['name', 'code', 'status', 'user_count', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['name', 'code', 'description']
    ordering = ['-created_at']
    
    def user_count(self, obj):
        return obj.user_count
    user_count.short_description = '用户数量'


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    """用户角色关联管理后台"""
    list_display = ['user', 'role', 'created_at']
    list_filter = ['role', 'created_at']
    search_fields = ['user__username', 'user__email', 'role__name']


@admin.register(RolePermission)
class RolePermissionAdmin(admin.ModelAdmin):
    """角色权限关联管理后台"""
    list_display = ['role', 'permission', 'created_at']
    list_filter = ['role', 'permission__type', 'created_at']
    search_fields = ['role__name', 'permission__name']
