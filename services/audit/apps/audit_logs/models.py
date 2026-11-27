import uuid

from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from civic_common.enums import AuditAction

__all__ = ["AuditAction", "AuditLog"]


class AuditLog(models.Model):
    """Immutable security audit trail and activity log."""

    public_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    # Id of the outbox event that produced this row; a repeated delivery is ignored.
    event_id = models.UUIDField(null=True, blank=True, unique=True, editable=False)
    # Public UUID of the user in the Identity service (no cross-service foreign key).
    actor_id = models.UUIDField(null=True, blank=True)
    actor_email = models.CharField(max_length=255, blank=True, default="system@civicsetu.internal")
    actor_role = models.CharField(max_length=30, blank=True, default="SYSTEM")
    action = models.CharField(max_length=50, choices=AuditAction.choices, default=AuditAction.SYSTEM_EVENT)
    entity_type = models.CharField(
        max_length=50,
        help_text=_("Type of entity affected (e.g. Complaint, User, Department, Feedback)"),
    )
    entity_id = models.CharField(
        max_length=100,
        blank=True,
        default="",
        help_text=_("Identifier or tracking code of affected entity"),
    )
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=500, blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True, help_text=_("Additional context, diffs, or payload attributes"))
    # When the action happened in the producing service, not when it arrived here.
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "audit_logs"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["actor_email"], name="idx_audit_actor_email"),
            models.Index(fields=["action"], name="idx_audit_action"),
            models.Index(fields=["entity_type"], name="idx_audit_entity_type"),
            models.Index(fields=["created_at"], name="idx_audit_created_at"),
        ]

    def __str__(self):
        return f"[{self.created_at:%Y-%m-%d %H:%M:%S}] {self.actor_email} ({self.actor_role}) -> {self.action} on {self.entity_type} ({self.entity_id})"
