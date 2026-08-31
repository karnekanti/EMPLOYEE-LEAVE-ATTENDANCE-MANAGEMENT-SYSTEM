from rest_framework import generics, status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db import transaction
from django.utils import timezone
from .models import Attendance
from .serializers import AttendanceSerializer
from .filters import AttendanceFilter
from common.pagination import StandardResultsSetPagination
from common.permissions import IsManagerOrAdmin

class ClockInView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        today = timezone.localdate()
        current_time = timezone.localtime().time()

        attendance, created = Attendance.objects.get_or_create(
            user=request.user,
            date=today,
            defaults={
                'clock_in': current_time,
                'status': (
                    Attendance.Status.LATE
                    if current_time.hour > 9 or (current_time.hour == 9 and current_time.minute > 30)
                    else Attendance.Status.PRESENT
                ),
            },
        )
        if not created:
            return Response(
                {"detail": "You have already clocked in today."},
                status=status.HTTP_400_BAD_REQUEST
            )
        return Response(AttendanceSerializer(attendance).data, status=status.HTTP_201_CREATED)

class ClockOutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        today = timezone.localdate()
        current_time = timezone.localtime().time()

        with transaction.atomic():
            attendance = Attendance.objects.select_for_update().filter(user=request.user, date=today).first()
            if not attendance:
                return Response(
                    {"detail": "You have not clocked in today yet."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if attendance.clock_out:
                return Response(
                    {"detail": "You have already clocked out today."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            attendance.clock_out = current_time
            attendance.save(update_fields=['clock_out'])
        return Response(AttendanceSerializer(attendance).data, status=status.HTTP_200_OK)

class MyAttendanceListView(generics.ListAPIView):
    serializer_class = AttendanceSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_class = AttendanceFilter
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        return Attendance.objects.filter(user=self.request.user).select_related('user', 'user__department').order_by('-date')

class TeamAttendanceListView(generics.ListAPIView):
    serializer_class = AttendanceSerializer
    permission_classes = [permissions.IsAuthenticated, IsManagerOrAdmin]
    filter_backends = [DjangoFilterBackend]
    filterset_class = AttendanceFilter
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        user = self.request.user
        queryset = Attendance.objects.select_related('user', 'user__department').order_by('-date')
        if user.role == 'MANAGER':
            return queryset.filter(user__department=user.department)
        return queryset.all()
