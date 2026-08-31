from django.db import migrations


DEFAULT_DEPARTMENTS = (
    ('Human Resources', 'Employee relations, hiring, and people operations.'),
    ('Engineering', 'Software development and technical operations.'),
    ('Finance', 'Financial planning, accounting, and reporting.'),
    ('Operations', 'Business operations and service delivery.'),
)


def seed_default_departments(apps, schema_editor):
    Department = apps.get_model('departments', 'Department')

    for name, description in DEFAULT_DEPARTMENTS:
        Department.objects.get_or_create(
            name=name,
            defaults={'description': description},
        )


class Migration(migrations.Migration):
    dependencies = [
        ('departments', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_default_departments, migrations.RunPython.noop),
    ]
