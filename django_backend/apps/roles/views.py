from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from apps.common.response import APIResponse
from apps.common.pagination import StandardResultsSetPagination
from .models import Role, UserRole
from .serializers import (
    RoleListSerializer, RoleDetailSerializer, RoleCreateSerializer,
    RoleUpdateSerializer, UserRoleSerializer
)
from .filters import RoleFilter


class RoleViewSet(viewsets.ModelViewSet):
    """角色管理视图集"""
    queryset = Role.objects.filter(is_active=True)
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = RoleFilter
    search_fields = ['name', 'code', 'description']
    ordering_fields = ['created_at', 'name', 'user_count']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        """根据动作选择序列化器"""
        if self.action == 'list':
            return RoleListSerializer
        elif self.action == 'create':
            return RoleCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return RoleUpdateSerializer
        return RoleDetailSerializer
    
    def list(self, request, *args, **kwargs):
        """角色列表"""
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return APIResponse.success(serializer.data)
    
    def create(self, request, *args, **kwargs):
        """创建角色"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            role = serializer.save()
            return APIResponse.success(
                RoleDetailSerializer(role).data,
                message="角色创建成功"
            )
        return APIResponse.error(
            message="角色创建失败",
            data=serializer.errors
        )
    
    def retrieve(self, request, *args, **kwargs):
        """角色详情"""
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return APIResponse.success(serializer.data)
    
    def update(self, request, *args, **kwargs):
        """更新角色"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        
        if serializer.is_valid():
            role = serializer.save()
            return APIResponse.success(
                RoleDetailSerializer(role).data,
                message="角色更新成功"
            )
        return APIResponse.error(
            message="角色更新失败",
            data=serializer.errors
        )
    
    def destroy(self, request, *args, **kwargs):
        """删除角色（软删除）"""
        instance = self.get_object()
        
        # 检查是否有用户关联此角色
        if instance.user_count > 0:
            return APIResponse.error(
                message="该角色下还有用户，无法删除",
                code=400
            )
        
        instance.soft_delete()
        return APIResponse.success(message="角色删除成功")
    
    @action(detail=True, methods=['patch'])
    def toggle_status(self, request, pk=None):
        """切换角色状态"""
        role = self.get_object()
        new_status = 'active' if role.status == 'inactive' else 'inactive'
        role.status = new_status
        role.save()
        
        action_text = "启用" if new_status == 'active' else "禁用"
        return APIResponse.success(
            RoleDetailSerializer(role).data,
            message=f"角色{action_text}成功"
        )
    
    @action(detail=True, methods=['post'])
    def assign_users(self, request, pk=None):
        """为角色分配用户"""
        role = self.get_object()
        user_ids = request.data.get('user_ids', [])
        
        if not user_ids:
            return APIResponse.error(message="请选择要分配的用户")
        
        from apps.users.models import User
        users = User.objects.filter(id__in=user_ids, is_active=True)
        
        # 创建用户角色关联
        created_count = 0
        for user in users:
            user_role, created = UserRole.objects.get_or_create(
                user=user,
                role=role,
                defaults={'is_active': True}
            )
            if created:
                created_count += 1
        
        return APIResponse.success(
            message=f"成功为角色分配 {created_count} 个用户"
        )
    
    @action(detail=True, methods=['delete'])
    def remove_users(self, request, pk=None):
        """移除角色下的用户"""
        role = self.get_object()
        user_ids = request.data.get('user_ids', [])
        
        if not user_ids:
            return APIResponse.error(message="请选择要移除的用户")
        
        removed_count = UserRole.objects.filter(
            role=role,
            user_id__in=user_ids
        ).delete()[0]
        
        return APIResponse.success(
            message=f"成功移除 {removed_count} 个用户"
        )
