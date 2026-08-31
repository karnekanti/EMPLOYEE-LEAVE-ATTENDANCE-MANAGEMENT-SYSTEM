from django_filters import rest_framework as filters
from .models import Attendance

class AttendanceFilter(filters.FilterSet):
    start_date = filters.DateFilter(field_name='date', lookup_expr='gte')
    end_date = filters.DateFilter(field_name='date', lookup_expr='lte')

    class Meta:
        model = Attendance
        fields = ['date', 'status', 'start_date', 'end_date']