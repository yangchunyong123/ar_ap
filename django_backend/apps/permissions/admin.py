from django.contrib import admin
from .models import Permission


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    """权限管理后台"""
    list_display = ['name', 'code', 'type', 'parent', 'status', 'sort_order', 'created_at']
    list_filter = ['type', 'status', 'created_at']
    search_fields = ['name', 'code', 'description']
    ordering = ['sort_order', '-created_at']
    
    fieldsets = (
        ('基本信息', {
            'fields': ('name', 'code', 'type', 'parent', 'description', 'status', 'sort_order')
        }),
        ('菜单权限', {
            'fields': ('path', 'icon'),
            'classes': ('collapse',)
        }),
        ('API权限', {
            'fields': ('method', 'url_pattern'),
            'classes': ('collapse',)
        }),
    )
