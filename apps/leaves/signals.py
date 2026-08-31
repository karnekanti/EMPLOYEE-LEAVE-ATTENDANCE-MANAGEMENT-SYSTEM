from django.conf import settings
from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import LeaveBalance, LeaveType


@receiver(post_save, sender=LeaveType)
def create_balances_for_existing_users(sender, instance, created, **kwargs):
    """Give every existing employee a balance when a leave type is added."""
    if not created:
        return

    from django.contrib.auth import get_user_model

    users = get_user_model().objects.all().only('pk')
    LeaveBalance.objects.bulk_create(
        [
            LeaveBalance(
                user=user,
                leave_type=instance,
                remaining_days=instance.default_days,
            )
            for user in users
        ],
        ignore_conflicts=True,
    )

@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_initial_leave_balances(sender, instance, created, **kwargs):
    """Create one balance per configured leave type for a newly registered user."""
    if not created:
        return

    def create_balances():
        LeaveBalance.objects.bulk_create(
            [LeaveBalance(user=instance, leave_type=leave_type, remaining_days=leave_type.default_days)
             for leave_type in LeaveType.objects.all()],
            ignore_conflicts=True,
        )

    transaction.on_commit(create_balances)
