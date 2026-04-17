import django_filters
from .models import Role


class RoleFilter(django_filters.FilterSet):
    """角色过滤器"""
    status = django_filters.ChoiceFilter(
        choices=[('active', '启用'), ('inactive', '禁用')],
        field_name='status'
    )
    created_at_start = django_filters.DateTimeFilter(
        field_name='created_at',
        lookup_expr='gte'
    )
    created_at_end = django_filters.DateTimeFilter(
        field_name='created_at',
        lookup_expr='lte'
    )
    has_users = django_filters.BooleanFilter(method='filter_has_users')
    
    class Meta:
        model = Role
        fields = ['status', 'created_at_start', 'created_at_end', 'has_users']
    
    def filter_has_users(self, queryset, name, value):
        """过滤是否有用户的角色"""
        if value:
            return queryset.filter(users__isnull=False).distinct()
        else:
            return queryset.filter(users__isnull=True).distinct()
