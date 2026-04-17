from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db.models import Q

from apps.common.response import APIResponse
from apps.common.pagination import StandardResultsSetPagination
from .models import User
from .serializers import (
    UserListSerializer, UserDetailSerializer, UserCreateSerializer,
    UserUpdateSerializer, UserProfileSerializer, ChangePasswordSerializer
)
from .filters import UserFilter


class UserViewSet(viewsets.ModelViewSet):
    """用户管理视图集"""
    queryset = User.objects.filter(is_active=True)
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = UserFilter
    search_fields = ['username', 'email', 'user_id']
    ordering_fields = ['created_at', 'last_login', 'username']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        """根据动作选择序列化器"""
        if self.action == 'list':
            return UserListSerializer
        elif self.action == 'create':
            return UserCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return UserUpdateSerializer
        elif self.action == 'profile':
            return UserProfileSerializer
        return UserDetailSerializer
    
    def list(self, request, *args, **kwargs):
        """用户列表"""
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return APIResponse.success(serializer.data)
    
    def create(self, request, *args, **kwargs):
        """创建用户"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return APIResponse.success(
                UserDetailSerializer(user).data,
                message="用户创建成功"
            )
        return APIResponse.error(
            message="用户创建失败",
            data=serializer.errors
        )
    
    def retrieve(self, request, *args, **kwargs):
        """用户详情"""
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return APIResponse.success(serializer.data)
    
    def update(self, request, *args, **kwargs):
        """更新用户"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        
        if serializer.is_valid():
            user = serializer.save()
            return APIResponse.success(
                UserDetailSerializer(user).data,
                message="用户更新成功"
            )
        return APIResponse.error(
            message="用户更新失败",
            data=serializer.errors
        )
    
    def destroy(self, request, *args, **kwargs):
        """删除用户（软删除）"""
        instance = self.get_object()
        instance.soft_delete()
        return APIResponse.success(message="用户删除成功")
    
    @action(detail=True, methods=['patch'])
    def toggle_status(self, request, pk=None):
        """切换用户状态"""
        user = self.get_object()
        new_status = 'active' if user.status == 'inactive' else 'inactive'
        user.status = new_status
        user.save()
        
        action_text = "启用" if new_status == 'active' else "禁用"
        return APIResponse.success(
            UserDetailSerializer(user).data,
            message=f"用户{action_text}成功"
        )
    
    @action(detail=False, methods=['get'])
    def profile(self, request):
        """获取当前用户信息"""
        serializer = self.get_serializer(request.user)
        return APIResponse.success(serializer.data)
    
    @action(detail=False, methods=['patch'])
    def update_profile(self, request):
        """更新当前用户信息"""
        serializer = UserProfileSerializer(
            request.user, 
            data=request.data, 
            partial=True
        )
        if serializer.is_valid():
            user = serializer.save()
            return APIResponse.success(
                serializer.data,
                message="个人信息更新成功"
            )
        return APIResponse.error(
            message="个人信息更新失败",
            data=serializer.errors
        )

    @action(detail=True, methods=['patch'], url_path='change_password')
    def change_password(self, request, pk=None):
        """修改用户密码"""
        user = self.get_object()
        print(f"Debug: 目标用户 ID: {user.id}, 用户名: {user.username}")
        print(f"Debug: 请求数据: {request.data}")
        
        serializer = ChangePasswordSerializer(data=request.data, context={'user': user})
        
        if serializer.is_valid():
            # 设置新密码
            user.set_password(serializer.validated_data['newPassword'])
            user.save()
            print(f"Debug: 密码修改成功")
            return APIResponse.success(message="密码修改成功")
        
        print(f"Debug: 序列化器验证失败: {serializer.errors}")
        return APIResponse.error(message="密码修改失败", data=serializer.errors)

    @action(detail=True, methods=['patch'], url_path='reset_password')
    def reset_password(self, request, pk=None):
        """重置用户密码为123456（仅超级管理员可操作）"""
        # 检查当前用户是否为超级管理员
        if not request.user.is_superuser:
            return APIResponse.error(message="权限不足，只有超级管理员可以重置密码", code=403)
        
        user = self.get_object()
        
        # 重置密码为123456
        user.set_password('123456')
        user.save()
        
        return APIResponse.success(
            message=f"用户 {user.username} 的密码已重置为 123456"
        )
