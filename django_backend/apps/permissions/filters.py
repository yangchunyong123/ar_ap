import django_filters
from .models import Permission, PermissionType


class PermissionFilter(django_filters.FilterSet):
    """权限过滤器"""
    type = django_filters.ChoiceFilter(
        choices=PermissionType.choices,
        field_name='type'
    )
    status = django_filters.ChoiceFilter(
        choices=[('active', '启用'), ('inactive', '禁用')],
        field_name='status'
    )
    parent = django_filters.NumberFilter(field_name='parent_id')
    has_parent = django_filters.BooleanFilter(method='filter_has_parent')
    created_at_start = django_filters.DateTimeFilter(
        field_name='created_at',
        lookup_expr='gte'
    )
    created_at_end = django_filters.DateTimeFilter(
        field_name='created_at',
        lookup_expr='lte'
    )
    
    class Meta:
        model = Permission
        fields = ['type', 'status', 'parent', 'has_parent', 'created_at_start', 'created_at_end']
    
    def filter_has_parent(self, queryset, name, value):
        """过滤是否有父级权限"""
        if value:
            return queryset.filter(parent__isnull=False)
        else:
            return queryset.filter(parent__isnull=True)
