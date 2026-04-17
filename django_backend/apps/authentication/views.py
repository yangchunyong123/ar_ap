from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import login, logout
from django.utils import timezone
from django.contrib.auth.hashers import make_password

from apps.common.response import APIResponse
from .serializers import (
    LoginSerializer, UserInfoSerializer, ChangePasswordSerializer,
    RegisterSerializer, RefreshTokenSerializer
)


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """用户登录"""
    serializer = LoginSerializer(data=request.data)
    
    if serializer.is_valid():
        user = serializer.validated_data['user']
        
        # 更新最后登录时间和IP
        user.last_login = timezone.now()
        user.last_login_ip = get_client_ip(request)
        user.save(update_fields=['last_login', 'last_login_ip'])
        
        # 生成JWT令牌
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        refresh_token = str(refresh)
        
        # 获取用户信息
        user_info = UserInfoSerializer(user, context={'request': request}).data
        
        return APIResponse.success({
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user_info,
            'expires_in': 24 * 60 * 60  # 24小时
        }, message="登录成功")
    
    return APIResponse.error(
        message="登录失败",
        data=serializer.errors
    )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """用户登出"""
    try:
        refresh_token = request.data.get('refresh_token')
        if refresh_token:
            token = RefreshToken(refresh_token)
            token.blacklist()
        
        return APIResponse.success(message="登出成功")
    except Exception:
        return APIResponse.success(message="登出成功")


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_info_view(request):
    """获取当前用户信息"""
    serializer = UserInfoSerializer(request.user, context={'request': request})
    return APIResponse.success(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password_view(request):
    """修改密码"""
    serializer = ChangePasswordSerializer(
        data=request.data,
        context={'request': request}
    )
    
    if serializer.is_valid():
        user = request.user
        user.password = make_password(serializer.validated_data['new_password'])
        user.save(update_fields=['password'])
        
        return APIResponse.success(message="密码修改成功")
    
    return APIResponse.error(
        message="密码修改失败",
        data=serializer.errors
    )


@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    """用户注册"""
    serializer = RegisterSerializer(data=request.data)
    
    if serializer.is_valid():
        user = serializer.save()
        
        # 生成JWT令牌
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        refresh_token = str(refresh)
        
        # 获取用户信息
        user_info = UserInfoSerializer(user, context={'request': request}).data
        
        return APIResponse.success({
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user_info,
            'expires_in': 24 * 60 * 60
        }, message="注册成功")
    
    return APIResponse.error(
        message="注册失败",
        data=serializer.errors
    )


@api_view(['POST'])
@permission_classes([AllowAny])
def refresh_token_view(request):
    """刷新访问令牌"""
    serializer = RefreshTokenSerializer(data=request.data)
    
    if serializer.is_valid():
        return APIResponse.success({
            'access_token': serializer.validated_data['access'],
            'expires_in': 24 * 60 * 60
        }, message="令牌刷新成功")
    
    return APIResponse.error(
        message="令牌刷新失败",
        data=serializer.errors
    )


def get_client_ip(request):
    """获取客户端IP地址"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip
