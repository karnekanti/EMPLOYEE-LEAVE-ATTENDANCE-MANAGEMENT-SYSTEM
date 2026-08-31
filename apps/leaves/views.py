from django.db import transaction
from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import LeaveType, LeaveBalance, LeaveRequest
from .serializers import LeaveTypeSerializer, LeaveBalanceSerializer, LeaveRequestSerializer
from .filters import LeaveRequestFilter
from common.pagination import StandardResultsSetPagination
from common.permissions import IsManagerOrAdmin, IsAdminUserRole

class LeaveTypeListCreateView(generics.ListCreateAPIView):
    queryset = LeaveType.objects.all()
    serializer_class = LeaveTypeSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated(), IsAdminUserRole()]
        return [permissions.IsAuthenticated()]

class MyLeaveBalanceListView(generics.ListAPIView):
    serializer_class = LeaveBalanceSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        return LeaveBalance.objects.filter(user=self.request.user).select_related('leave_type')

class LeaveRequestListCreateView(generics.ListCreateAPIView):
    serializer_class = LeaveRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_class = LeaveRequestFilter
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        return LeaveRequest.objects.filter(user=self.request.user).select_related('user', 'leave_type', 'reviewed_by').order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class PendingLeaveRequestsView(generics.ListAPIView):
    serializer_class = LeaveRequestSerializer
    permission_classes = [permissions.IsAuthenticated, IsManagerOrAdmin]
    filter_backends = [DjangoFilterBackend]
    filterset_class = LeaveRequestFilter
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        user = self.request.user
        queryset = LeaveRequest.objects.filter(status='PENDING').select_related('user', 'leave_type', 'reviewed_by')
        if user.role == 'MANAGER':
            return queryset.filter(user__department=user.department)
        return queryset.all()

class LeaveActionView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsManagerOrAdmin]

    def patch(self, request, pk, action):
        requested_status = {'approve': LeaveRequest.Status.APPROVED, 'reject': LeaveRequest.Status.REJECTED}.get(action)
        if requested_status is None:
            return Response({"detail": "Invalid action. Use 'approve' or 'reject'."}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            leave_req = LeaveRequest.objects.select_for_update().select_related('user', 'leave_type').filter(pk=pk).first()
            if not leave_req:
                return Response({"detail": "Leave request not found."}, status=status.HTTP_404_NOT_FOUND)
            if request.user.role == 'MANAGER' and leave_req.user.department_id != request.user.department_id:
                return Response({"detail": "You can only review requests from your department."}, status=status.HTTP_403_FORBIDDEN)
            if leave_req.status != LeaveRequest.Status.PENDING:
                return Response({"detail": "Only pending leave requests can be reviewed."}, status=status.HTTP_400_BAD_REQUEST)
            if requested_status == LeaveRequest.Status.APPROVED:
                days_requested = (leave_req.end_date - leave_req.start_date).days + 1
                balance = LeaveBalance.objects.select_for_update().filter(user=leave_req.user, leave_type=leave_req.leave_type).first()
                if not balance or balance.remaining_days < days_requested:
                    return Response({"detail": "Insufficient leave balance."}, status=status.HTTP_400_BAD_REQUEST)
                balance.remaining_days -= days_requested
                balance.save(update_fields=['remaining_days'])
            leave_req.status = requested_status
            leave_req.reviewed_by = request.user
            leave_req.save(update_fields=['status', 'reviewed_by'])
        return Response(LeaveRequestSerializer(leave_req).data, status=status.HTTP_200_OK)
