from django_filters import rest_framework as filters
from .models import LeaveRequest

class LeaveRequestFilter(filters.FilterSet):
    start_date_after = filters.DateFilter(field_name='start_date', lookup_expr='gte')
    start_date_before = filters.DateFilter(field_name='start_date', lookup_expr='lte')
    end_date_after = filters.DateFilter(field_name='end_date', lookup_expr='gte')
    end_date_before = filters.DateFilter(field_name='end_date', lookup_expr='lte')

    class Meta:
        model = LeaveRequest
        fields = ['status', 'leave_type', 'start_date', 'end_date']
