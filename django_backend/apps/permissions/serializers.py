from rest_framework import serializers
from .models import Permission, PermissionType


class PermissionListSerializer(serializers.ModelSerializer):
    """权限列表序列化器"""
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    level = serializers.ReadOnlyField()
    full_path = serializers.ReadOnlyField()
    created_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', read_only=True)
    
    class Meta:
        model = Permission
        fields = [
            'id', 'name', 'code', 'type', 'type_display', 'parent',
            'parent_name', 'description', 'status', 'level', 'full_path',
            'sort_order', 'created_at'
        ]


class PermissionDetailSerializer(serializers.ModelSerializer):
    """权限详情序列化器"""
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    level = serializers.ReadOnlyField()
    full_path = serializers.ReadOnlyField()
    children = serializers.SerializerMethodField()
    created_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', read_only=True)
    updated_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', read_only=True)
    
    class Meta:
        model = Permission
        fields = [
            'id', 'name', 'code', 'type', 'type_display', 'parent',
            'parent_name', 'description', 'status', 'level', 'full_path',
            'sort_order', 'path', 'icon', 'method', 'url_pattern',
            'children', 'created_at', 'updated_at'
        ]
    
    def get_children(self, obj):
        """获取子权限"""
        children = obj.get_children()
        return PermissionListSerializer(children, many=True).data


class PermissionCreateSerializer(serializers.ModelSerializer):
    """权限创建序列化器"""
    
    class Meta:
        model = Permission
        fields = [
            'name', 'code', 'type', 'parent', 'description', 'status',
            'sort_order', 'path', 'icon', 'method', 'url_pattern'
        ]
    
    def validate_code(self, value):
        """验证权限代码唯一性"""
        if Permission.objects.filter(code=value).exists():
            raise serializers.ValidationError("权限代码已存在")
        return value
    
    def validate(self, attrs):
        """验证权限数据"""
        permission_type = attrs.get('type')
        parent = attrs.get('parent')
        
        # 验证父级权限
        if parent and parent.type == PermissionType.BUTTON:
            raise serializers.ValidationError("按钮类型权限不能作为父级权限")
        
        # 验证菜单权限必须有路径
        if permission_type == PermissionType.MENU and not attrs.get('path'):
            raise serializers.ValidationError("菜单类型权限必须设置路由路径")
        
        # 验证API权限必须有方法和URL模式
        if permission_type == PermissionType.API:
            if not attrs.get('method'):
                raise serializers.ValidationError("API类型权限必须设置请求方法")
            if not attrs.get('url_pattern'):
                raise serializers.ValidationError("API类型权限必须设置URL模式")
        
        return attrs


class PermissionUpdateSerializer(serializers.ModelSerializer):
    """权限更新序列化器"""
    
    class Meta:
        model = Permission
        fields = [
            'name', 'code', 'type', 'parent', 'description', 'status',
            'sort_order', 'path', 'icon', 'method', 'url_pattern'
        ]
    
    def validate_code(self, value):
        """验证权限代码唯一性（排除当前权限）"""
        if Permission.objects.filter(code=value).exclude(id=self.instance.id).exists():
            raise serializers.ValidationError("权限代码已存在")
        return value
    
    def validate_parent(self, value):
        """验证父级权限（不能设置自己或子权限为父级）"""
        if value and value.id == self.instance.id:
            raise serializers.ValidationError("不能设置自己为父级权限")
        
        if value:
            # 检查是否会形成循环引用
            descendants = self.instance.get_descendants()
            if value in descendants:
                raise serializers.ValidationError("不能设置子权限为父级权限")
        
        return value
    
    def validate(self, attrs):
        """验证权限数据"""
        permission_type = attrs.get('type', self.instance.type)
        parent = attrs.get('parent', self.instance.parent)
        
        # 验证父级权限
        if parent and parent.type == PermissionType.BUTTON:
            raise serializers.ValidationError("按钮类型权限不能作为父级权限")
        
        # 验证菜单权限必须有路径
        if permission_type == PermissionType.MENU:
            path = attrs.get('path', self.instance.path)
            if not path:
                raise serializers.ValidationError("菜单类型权限必须设置路由路径")
        
        # 验证API权限必须有方法和URL模式
        if permission_type == PermissionType.API:
            method = attrs.get('method', self.instance.method)
            url_pattern = attrs.get('url_pattern', self.instance.url_pattern)
            if not method:
                raise serializers.ValidationError("API类型权限必须设置请求方法")
            if not url_pattern:
                raise serializers.ValidationError("API类型权限必须设置URL模式")
        
        return attrs


class PermissionTreeSerializer(serializers.ModelSerializer):
    """权限树形结构序列化器"""
    children = serializers.SerializerMethodField()
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    created_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', read_only=True)
    
    class Meta:
        model = Permission
        fields = [
            'id', 'name', 'code', 'type', 'type_display', 'parent',
            'parent_name', 'status', 'sort_order', 'description', 
            'path', 'icon', 'method', 'url_pattern', 'created_at', 'children'
        ]
    
    def get_children(self, obj):
        """递归获取子权限"""
        children = obj.get_children()
        return PermissionTreeSerializer(children, many=True).data
