from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from apps.common.response import APIResponse
from apps.common.pagination import StandardResultsSetPagination
from .models import Permission
from .serializers import (
    PermissionListSerializer, PermissionDetailSerializer,
    PermissionCreateSerializer, PermissionUpdateSerializer,
    PermissionTreeSerializer
)
from .filters import PermissionFilter


class PermissionViewSet(viewsets.ModelViewSet):
    """权限管理视图集"""
    queryset = Permission.objects.filter(is_active=True)
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = PermissionFilter
    search_fields = ['name', 'code', 'description']
    ordering_fields = ['created_at', 'sort_order', 'name']
    ordering = ['sort_order', '-created_at']
    
    def get_serializer_class(self):
        """根据动作选择序列化器"""
        if self.action == 'list':
            return PermissionListSerializer
        elif self.action == 'create':
            return PermissionCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return PermissionUpdateSerializer
        elif self.action == 'tree':
            return PermissionTreeSerializer
        return PermissionDetailSerializer
    
    def list(self, request, *args, **kwargs):
        """权限列表"""
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return APIResponse.success(serializer.data)
    
    def create(self, request, *args, **kwargs):
        """创建权限"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            permission = serializer.save()
            return APIResponse.success(
                PermissionDetailSerializer(permission).data,
                message="权限创建成功"
            )
        return APIResponse.error(
            message="权限创建失败",
            data=serializer.errors
        )
    
    def retrieve(self, request, *args, **kwargs):
        """权限详情"""
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return APIResponse.success(serializer.data)
    
    def update(self, request, *args, **kwargs):
        """更新权限"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        
        if serializer.is_valid():
            permission = serializer.save()
            return APIResponse.success(
                PermissionDetailSerializer(permission).data,
                message="权限更新成功"
            )
        return APIResponse.error(
            message="权限更新失败",
            data=serializer.errors
        )
    
    def destroy(self, request, *args, **kwargs):
        """删除权限（软删除）"""
        instance = self.get_object()
        
        # 检查是否有子权限
        if instance.children.filter(is_active=True).exists():
            return APIResponse.error(
                message="该权限下还有子权限，无法删除",
                code=400
            )
        
        # 检查是否有角色关联此权限
        if instance.roles.filter(is_active=True).exists():
            return APIResponse.error(
                message="该权限已被角色使用，无法删除",
                code=400
            )
        
        instance.soft_delete()
        return APIResponse.success(message="权限删除成功")
    
    @action(detail=True, methods=['patch'])
    def toggle_status(self, request, pk=None):
        """切换权限状态"""
        permission = self.get_object()
        new_status = 'active' if permission.status == 'inactive' else 'inactive'
        permission.status = new_status
        permission.save()
        
        action_text = "启用" if new_status == 'active' else "禁用"
        return APIResponse.success(
            PermissionDetailSerializer(permission).data,
            message=f"权限{action_text}成功"
        )
    
    @action(detail=False, methods=['get'])
    def tree(self, request):
        """获取权限树形结构"""
        # 只获取根权限（没有父级的权限）
        root_permissions = self.get_queryset().filter(parent__isnull=True)
        serializer = self.get_serializer(root_permissions, many=True)
        return APIResponse.success(serializer.data)
    
    @action(detail=False, methods=['get'])
    def menu_tree(self, request):
        """获取菜单权限树形结构"""
        # 只获取菜单类型的权限
        menu_permissions = self.get_queryset().filter(
            type='menu',
            parent__isnull=True
        )
        serializer = PermissionTreeSerializer(menu_permissions, many=True)
        return APIResponse.success(serializer.data)
    
    @action(detail=True, methods=['get'])
    def children(self, request, pk=None):
        """获取子权限列表"""
        parent = self.get_object()
        children = parent.get_children()
        serializer = PermissionListSerializer(children, many=True)
        return APIResponse.success(serializer.data)
