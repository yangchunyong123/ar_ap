from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.hashers import make_password
from .models import User


class UserListSerializer(serializers.ModelSerializer):
    """用户列表序列化器"""
    role = serializers.SerializerMethodField()
    last_login = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', read_only=True)
    created_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'user_id', 'username', 'email', 'phone', 'avatar',
            'status', 'role', 'last_login', 'created_at', 'is_active'
        ]
    
    def get_role(self, obj):
        """获取用户角色ID"""
        active_roles = obj.roles.filter(status='active')
        return active_roles.first().id if active_roles.exists() else None


class UserDetailSerializer(serializers.ModelSerializer):
    """用户详情序列化器"""
    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()
    last_login = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', read_only=True)
    created_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', read_only=True)
    updated_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'user_id', 'username', 'email', 'phone', 'avatar',
            'status', 'roles', 'permissions', 'last_login', 'last_login_ip',
            'created_at', 'updated_at', 'is_active'
        ]
    
    def get_roles(self, obj):
        """获取用户角色列表"""
        return obj.role_names
    
    def get_permissions(self, obj):
        """获取用户权限列表"""
        return obj.permission_codes


class UserCreateSerializer(serializers.ModelSerializer):
    """用户创建序列化器"""
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    role = serializers.IntegerField(write_only=True, required=False)
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'phone', 'password', 'password_confirm',
            'status', 'avatar', 'role'
        ]
    
    def validate(self, attrs):
        """验证密码确认"""
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("两次输入的密码不一致")
        attrs.pop('password_confirm')
        return attrs
    
    def validate_email(self, value):
        """验证邮箱唯一性"""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("该邮箱已被注册")
        return value
    
    def create(self, validated_data):
        """创建用户"""
        role_id = validated_data.pop('role', None)
        validated_data['password'] = make_password(validated_data['password'])
        user = super().create(validated_data)
        
        # 分配角色
        if role_id:
            from apps.roles.models import Role, UserRole
            try:
                role = Role.objects.get(id=role_id, status='active')
                UserRole.objects.create(user=user, role=role)
            except Role.DoesNotExist:
                pass
        
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """用户更新序列化器"""
    password = serializers.CharField(write_only=True, required=False, validators=[validate_password])
    role = serializers.IntegerField(write_only=True, required=False)
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'phone', 'status', 'avatar', 'password', 'role'
        ]
    
    def validate_email(self, value):
        """验证邮箱唯一性（排除当前用户）"""
        if User.objects.filter(email=value).exclude(id=self.instance.id).exists():
            raise serializers.ValidationError("该邮箱已被注册")
        return value
    
    def update(self, instance, validated_data):
        """更新用户"""
        role_id = validated_data.pop('role', None)
        
        if 'password' in validated_data:
            instance.set_password(validated_data['password'])
            instance.save()
            validated_data.pop('password')
        
        # 更新角色
        if role_id is not None:
            from apps.roles.models import Role, UserRole
            # 删除现有角色
            UserRole.objects.filter(user=instance).delete()
            # 分配新角色
            try:
                role = Role.objects.get(id=role_id, status='active')
                UserRole.objects.create(user=instance, role=role)
            except Role.DoesNotExist:
                pass
        
        return super().update(instance, validated_data)


class ChangePasswordSerializer(serializers.Serializer):
    """修改密码序列化器"""
    oldPassword = serializers.CharField(required=True, write_only=True)
    newPassword = serializers.CharField(required=True, write_only=True, validators=[validate_password])
    confirmPassword = serializers.CharField(required=True, write_only=True)

    def validate(self, data):
        """验证新密码和确认密码是否一致"""
        if data['newPassword'] != data['confirmPassword']:
            raise serializers.ValidationError({"confirmPassword": "两次输入的密码不一致"})
        
        # 验证旧密码是否正确
        user = self.context.get('user')
        if not user:
            raise serializers.ValidationError({"oldPassword": "用户信息不存在"})
        if not user.check_password(data['oldPassword']):
            raise serializers.ValidationError({"oldPassword": "旧密码不正确"})
        
        return data
        



class UserProfileSerializer(serializers.ModelSerializer):
    """用户个人资料序列化器"""
    roles = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'user_id', 'username', 'email', 'phone', 'avatar',
            'roles', 'last_login', 'created_at'
        ]
        read_only_fields = ['id', 'user_id', 'last_login', 'created_at']
    
    def get_roles(self, obj):
        """获取用户角色列表"""
        return obj.role_names
