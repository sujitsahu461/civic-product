import uuid

from django.db import models
from django.utils import timezone

from civic_common.enums import NotificationType

__all__ = ["Notification", "NotificationType"]


class Notification(models.Model):
    """In-app notification delivered to a user."""

    public_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    # Id of the outbox event that produced this row; a repeated delivery is ignored.
    event_id = models.UUIDField(null=True, blank=True, unique=True, editable=False)
    # Public UUID of the user in the Identity service.
    recipient_id = models.UUIDField()
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(
        max_length=30, choices=NotificationType.choices, default=NotificationType.SYSTEM
    )
    # The complaint lives in the Grievance service; what the app shows is copied here.
    complaint_id = models.UUIDField(null=True, blank=True)
    complaint_tracking_code = models.CharField(max_length=30, blank=True, default="")
    complaint_title = models.CharField(max_length=200, blank=True, default="")
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "notifications"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["recipient_id", "is_read"], name="idx_notif_recipient_read"),
            models.Index(fields=["created_at"], name="idx_notif_created_at"),
        ]

    def __str__(self):
        return f"[{self.notification_type}] {self.title} -> {self.recipient_id}"
