from django.urls import path
from .views import (
    LeaveTypeListCreateView,
    MyLeaveBalanceListView,
    LeaveRequestListCreateView,
    PendingLeaveRequestsView,
    LeaveActionView
)

urlpatterns = [
    path('types/', LeaveTypeListCreateView.as_view(), name='leave_types'),
    path('balances/', MyLeaveBalanceListView.as_view(), name='my_leave_balances'),
    path('requests/', LeaveRequestListCreateView.as_view(), name='leave_requests'),
    path('pending/', PendingLeaveRequestsView.as_view(), name='pending_leave_requests'),
    path('requests/<int:pk>/<str:action>/', LeaveActionView.as_view(), name='leave_action'),
]