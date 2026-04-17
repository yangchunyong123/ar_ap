import django_filters
from .models import User


class UserFilter(django_filters.FilterSet):
    """用户过滤器"""
    status = django_filters.ChoiceFilter(
        choices=[('active', '启用'), ('inactive', '禁用')],
        field_name='status'
    )
    role = django_filters.CharFilter(method='filter_by_role')
    created_at_start = django_filters.DateTimeFilter(
        field_name='created_at',
        lookup_expr='gte'
    )
    created_at_end = django_filters.DateTimeFilter(
        field_name='created_at',
        lookup_expr='lte'
    )
    
    class Meta:
        model = User
        fields = ['status', 'role', 'created_at_start', 'created_at_end']
    
    def filter_by_role(self, queryset, name, value):
        """根据角色过滤"""
        return queryset.filter(roles__name__icontains=value)
