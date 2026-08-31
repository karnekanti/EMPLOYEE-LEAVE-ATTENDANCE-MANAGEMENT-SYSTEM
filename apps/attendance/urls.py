from django.urls import path
from .views import ClockInView, ClockOutView, MyAttendanceListView, TeamAttendanceListView

urlpatterns = [
    path('clock-in/', ClockInView.as_view(), name='clock_in'),
    path('clock-out/', ClockOutView.as_view(), name='clock_out'),
    path('my/', MyAttendanceListView.as_view(), name='my_attendance'),
    path('team/', TeamAttendanceListView.as_view(), name='team_attendance'),
]