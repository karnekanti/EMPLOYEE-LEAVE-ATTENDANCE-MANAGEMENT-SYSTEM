from django.db import migrations


DEFAULT_LEAVE_TYPES = (
    ('Casual Leave', 12),
    ('Sick Leave', 10),
    ('Earned Leave', 15),
    ('Unpaid Leave', 0),
)


def seed_leave_types_and_balances(apps, schema_editor):
    LeaveType = apps.get_model('leaves', 'LeaveType')
    LeaveBalance = apps.get_model('leaves', 'LeaveBalance')
    User = apps.get_model('accounts', 'CustomUser')

    for name, default_days in DEFAULT_LEAVE_TYPES:
        leave_type, _ = LeaveType.objects.get_or_create(
            name=name,
            defaults={'default_days': default_days},
        )
        LeaveBalance.objects.bulk_create(
            [
                LeaveBalance(
                    user=user,
                    leave_type=leave_type,
                    remaining_days=leave_type.default_days,
                )
                for user in User.objects.all().only('pk')
            ],
            ignore_conflicts=True,
        )


class Migration(migrations.Migration):
    dependencies = [
        ('leaves', '0002_leaverequest_supporting_document'),
    ]

    operations = [
        migrations.RunPython(seed_leave_types_and_balances, migrations.RunPython.noop),
    ]
