import pytest
from django.contrib.auth import get_user_model

from apps.leaves.models import LeaveBalance, LeaveType


@pytest.mark.django_db(transaction=True)
def test_new_user_receives_default_leave_balances():
    leave_type = LeaveType.objects.create(name='Test Leave', default_days=10)
    user = get_user_model().objects.create_user(
        email='new.employee@example.com',
        username='new-employee',
        password='a-safe-password',
    )

    balance = LeaveBalance.objects.get(user=user, leave_type=leave_type)
    assert balance.remaining_days == 10


@pytest.mark.django_db(transaction=True)
def test_new_leave_type_creates_balances_for_existing_users():
    user = get_user_model().objects.create_user(
        email='existing.employee@example.com',
        username='existing-employee',
        password='a-safe-password',
    )

    leave_type = LeaveType.objects.create(name='Special Test Leave', default_days=5)

    balance = LeaveBalance.objects.get(user=user, leave_type=leave_type)
    assert balance.remaining_days == 5
