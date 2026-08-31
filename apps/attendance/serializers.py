from rest_framework import serializers
from .models import Attendance

class AttendanceSerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source='user.email', read_only=True)
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    department_name = serializers.CharField(source='user.department.name', read_only=True)

    class Meta:
        model = Attendance
        fields = ('id', 'user', 'user_email', 'user_name', 'department_name', 'date', 'clock_in', 'clock_out', 'status')
        read_only_fields = ('user', 'date', 'clock_in', 'clock_out', 'status')