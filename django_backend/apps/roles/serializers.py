from rest_framework import serializers
from .models import Role, UserRole, RolePermission


class RoleListSerializer(serializers.ModelSerializer):
    """角色列表序列化器"""
    user_count = serializers.ReadOnlyField()
    created_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', read_only=True)
    
    class Meta:
        model = Role
        fields = [
            'id', 'name', 'code', 'description', 'status',
            'user_count', 'created_at'
        ]


class RoleDetailSerializer(serializers.ModelSerializer):
    """角色详情序列化器"""
    user_count = serializers.ReadOnlyField()
    permission_codes = serializers.ReadOnlyField()
    users = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()
    created_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', read_only=True)
    updated_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', read_only=True)
    
    class Meta:
        model = Role
        fields = [
            'id', 'name', 'code', 'description', 'status',
            'user_count', 'permission_codes', 'users', 'permissions',
            'created_at', 'updated_at'
        ]
    
    def get_users(self, obj):
        """获取角色下的用户列表"""
        users = obj.users.filter(is_active=True)
        return [
            {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'user_id': user.user_id
            }
            for user in users
        ]
    
    def get_permissions(self, obj):
        """获取角色权限列表"""
        permissions = obj.permissions.filter(status='active')
        return [
            {
                'id': perm.id,
                'name': perm.name,
                'code': perm.code,
                'type': perm.type
            }
            for perm in permissions
        ]


class RoleCreateSerializer(serializers.ModelSerializer):
    """角色创建序列化器"""
    permission_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
        help_text="权限ID列表"
    )
    
    class Meta:
        model = Role
        fields = ['name', 'code', 'description', 'status', 'permission_ids']
    
    def validate_code(self, value):
        """验证角色代码唯一性"""
        if Role.objects.filter(code=value).exists():
            raise serializers.ValidationError("角色代码已存在")
        return value
    
    def validate_name(self, value):
        """验证角色名称唯一性"""
        if Role.objects.filter(name=value).exists():
            raise serializers.ValidationError("角色名称已存在")
        return value
    
    def create(self, validated_data):
        """创建角色"""
        permission_ids = validated_data.pop('permission_ids', [])
        role = Role.objects.create(**validated_data)
        
        # 分配权限
        if permission_ids:
            from apps.permissions.models import Permission
            permissions = Permission.objects.filter(id__in=permission_ids)
            for permission in permissions:
                RolePermission.objects.create(role=role, permission=permission)
        
        return role


class RoleUpdateSerializer(serializers.ModelSerializer):
    """角色更新序列化器"""
    permission_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
        help_text="权限ID列表"
    )
    
    class Meta:
        model = Role
        fields = ['name', 'code', 'description', 'status', 'permission_ids']
    
    def validate_code(self, value):
        """验证角色代码唯一性（排除当前角色）"""
        if Role.objects.filter(code=value).exclude(id=self.instance.id).exists():
            raise serializers.ValidationError("角色代码已存在")
        return value
    
    def validate_name(self, value):
        """验证角色名称唯一性（排除当前角色）"""
        if Role.objects.filter(name=value).exclude(id=self.instance.id).exists():
            raise serializers.ValidationError("角色名称已存在")
        return value
    
    def update(self, instance, validated_data):
        """更新角色"""
        permission_ids = validated_data.pop('permission_ids', None)
        
        # 更新角色基本信息
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # 更新权限关联
        if permission_ids is not None:
            # 删除现有权限关联
            RolePermission.objects.filter(role=instance).delete()
            
            # 创建新的权限关联
            if permission_ids:
                from apps.permissions.models import Permission
                permissions = Permission.objects.filter(id__in=permission_ids)
                for permission in permissions:
                    RolePermission.objects.create(role=instance, permission=permission)
        
        return instance


class UserRoleSerializer(serializers.ModelSerializer):
    """用户角色关联序列化器"""
    user_info = serializers.SerializerMethodField()
    role_info = serializers.SerializerMethodField()
    
    class Meta:
        model = UserRole
        fields = ['id', 'user', 'role', 'user_info', 'role_info', 'created_at']
    
    def get_user_info(self, obj):
        """获取用户信息"""
        return {
            'id': obj.user.id,
            'username': obj.user.username,
            'email': obj.user.email,
            'user_id': obj.user.user_id
        }
    
    def get_role_info(self, obj):
        """获取角色信息"""
        return {
            'id': obj.role.id,
            'name': obj.role.name,
            'code': obj.role.code
        }
