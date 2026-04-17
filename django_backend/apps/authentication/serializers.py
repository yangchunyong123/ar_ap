from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.tokens import RefreshToken
from apps.users.models import User


class LoginSerializer(serializers.Serializer):
    """登录序列化器"""
    email = serializers.EmailField(help_text="邮箱")
    password = serializers.CharField(help_text="密码")
    
    def validate(self, attrs):
        """验证登录信息"""
        email = attrs.get('email')
        password = attrs.get('password')
        
        if email and password:
            # 使用邮箱进行认证
            user = authenticate(username=email, password=password)
            
            if not user:
                raise serializers.ValidationError("邮箱或密码错误")
            
            if not user.is_active:
                raise serializers.ValidationError("账户已被禁用")
            
            if user.status == 'inactive':
                raise serializers.ValidationError("账户状态异常，请联系管理员")
            
            attrs['user'] = user
            return attrs
        else:
            raise serializers.ValidationError("请输入邮箱和密码")


class UserInfoSerializer(serializers.ModelSerializer):
    """用户信息序列化器"""
    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()
    avatar_url = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'user_id', 'username', 'email', 'phone',
            'avatar', 'avatar_url', 'roles', 'permissions',
            'last_login', 'created_at'
        ]
    
    def get_roles(self, obj):
        """获取用户角色"""
        return obj.role_names
    
    def get_permissions(self, obj):
        """获取用户权限"""
        return obj.permission_codes
    
    def get_avatar_url(self, obj):
        """获取头像URL"""
        if obj.avatar:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.avatar.url)
        return None


class ChangePasswordSerializer(serializers.Serializer):
    """修改密码序列化器"""
    old_password = serializers.CharField(help_text="原密码")
    new_password = serializers.CharField(
        help_text="新密码",
        validators=[validate_password]
    )
    confirm_password = serializers.CharField(help_text="确认新密码")
    
    def validate_old_password(self, value):
        """验证原密码"""
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("原密码错误")
        return value
    
    def validate(self, attrs):
        """验证密码确认"""
        if attrs['new_password'] != attrs['confirm_password']:
            raise serializers.ValidationError("两次输入的新密码不一致")
        return attrs


class RegisterSerializer(serializers.ModelSerializer):
    """注册序列化器"""
    password = serializers.CharField(
        write_only=True,
        validators=[validate_password],
        help_text="密码"
    )
    confirm_password = serializers.CharField(
        write_only=True,
        help_text="确认密码"
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'confirm_password']
    
    def validate_email(self, value):
        """验证邮箱唯一性"""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("该邮箱已被注册")
        return value
    
    def validate(self, attrs):
        """验证密码确认"""
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError("两次输入的密码不一致")
        attrs.pop('confirm_password')
        return attrs
    
    def create(self, validated_data):
        """创建用户"""
        user = User.objects.create_user(**validated_data)
        return user


class RefreshTokenSerializer(serializers.Serializer):
    """刷新令牌序列化器"""
    refresh = serializers.CharField(help_text="刷新令牌")
    
    def validate(self, attrs):
        """验证刷新令牌"""
        try:
            refresh = RefreshToken(attrs['refresh'])
            attrs['access'] = str(refresh.access_token)
            return attrs
        except Exception:
            raise serializers.ValidationError("无效的刷新令牌")
