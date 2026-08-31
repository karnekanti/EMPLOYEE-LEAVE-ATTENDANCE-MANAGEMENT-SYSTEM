from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models
from pathlib import Path
import uuid


def leave_document_upload_path(instance, filename):
    """Store uploads under an unguessable, user-specific path."""
    extension = Path(filename).suffix.lower()
    return f"leave-documents/{instance.user_id}/{uuid.uuid4()}{extension}"

class LeaveType(models.Model):
    name = models.CharField(max_length=50, unique=True)
    default_days = models.PositiveIntegerField(default=12)

    def __str__(self):
        return self.name

class LeaveBalance(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='leave_balances'
    )
    leave_type = models.ForeignKey(LeaveType, on_delete=models.CASCADE)
    remaining_days = models.PositiveIntegerField()

    class Meta:
        unique_together = ('user', 'leave_type')

    def __str__(self):
        return f"{self.user.email} - {self.leave_type.name}: {self.remaining_days} days"

class LeaveRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='leave_requests'
    )
    leave_type = models.ForeignKey(LeaveType, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()
    supporting_document = models.FileField(
        upload_to=leave_document_upload_path,
        validators=[FileExtensionValidator(['pdf', 'jpg', 'jpeg', 'png'])],
        null=True,
        blank=True,
        help_text='Optional medical certificate or other supporting document.',
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_leaves'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} - {self.leave_type.name} ({self.status})"
