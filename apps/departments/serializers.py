from rest_framework import serializers
from .models import Department
from django.contrib.auth import get_user_model

User = get_user_model()

class DepartmentSerializer(serializers.ModelSerializer):
    manager_name = serializers.CharField(source='manager.get_full_name', read_only=True)
    total_employees = serializers.IntegerField(source='employees.count', read_only=True)

    class Meta:
        model = Department
        fields = ('id', 'name', 'description', 'manager', 'manager_name', 'total_employees', 'created_at')