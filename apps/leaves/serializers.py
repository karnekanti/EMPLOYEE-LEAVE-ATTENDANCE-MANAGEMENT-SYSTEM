from rest_framework import serializers
from .models import LeaveType, LeaveBalance, LeaveRequest


MAX_SUPPORTING_DOCUMENT_SIZE = 5 * 1024 * 1024  # 5 MiB
ALLOWED_DOCUMENT_CONTENT_TYPES = {
    'application/pdf',
    'image/jpeg',
    'image/png',
}

class LeaveTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeaveType
        fields = '__all__'

class LeaveBalanceSerializer(serializers.ModelSerializer):
    leave_type_name = serializers.CharField(source='leave_type.name', read_only=True)

    class Meta:
        model = LeaveBalance
        fields = ('id', 'user', 'leave_type', 'leave_type_name', 'remaining_days')

class LeaveRequestSerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source='user.email', read_only=True)
    leave_type_name = serializers.CharField(source='leave_type.name', read_only=True)

    class Meta:
        model = LeaveRequest
        fields = ('id', 'user', 'user_email', 'leave_type', 'leave_type_name', 'start_date', 'end_date', 'reason', 'supporting_document', 'status', 'reviewed_by', 'created_at')
        read_only_fields = ('user', 'status', 'reviewed_by', 'created_at')

    def validate_supporting_document(self, value):
        if value.size > MAX_SUPPORTING_DOCUMENT_SIZE:
            raise serializers.ValidationError('Supporting documents must be 5 MiB or smaller.')

        content_type = getattr(value, 'content_type', None)
        if content_type and content_type not in ALLOWED_DOCUMENT_CONTENT_TYPES:
            raise serializers.ValidationError('Only PDF, JPG, JPEG, and PNG files are allowed.')
        return value

    def validate(self, attrs):
        user = self.context['request'].user
        leave_type = attrs.get('leave_type')
        start_date = attrs.get('start_date')
        end_date = attrs.get('end_date')

        start_date = start_date or getattr(self.instance, 'start_date', None)
        end_date = end_date or getattr(self.instance, 'end_date', None)
        leave_type = leave_type or getattr(self.instance, 'leave_type', None)

        if start_date and end_date and start_date > end_date:
            raise serializers.ValidationError({"end_date": "End date must be greater than or equal to start date."})

        days_requested = (end_date - start_date).days + 1
        balance = LeaveBalance.objects.filter(user=user, leave_type=leave_type).first()

        if not balance or balance.remaining_days < days_requested:
            raise serializers.ValidationError({"leave_type": "Insufficient leave balance for this request."})

        return attrs
