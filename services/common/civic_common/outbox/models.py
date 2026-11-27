import uuid

from django.db import models


class OutboxEvent(models.Model):
    """A message for another service, saved in the same transaction as the change that caused it.

    The relay (``manage.py relay_outbox``) delivers unsent rows and retries failures,
    so an audit entry or notification is not lost when the other service is down.
    """

    event_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    destination = models.CharField(max_length=30)
    payload = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    attempts = models.PositiveIntegerField(default=0)
    last_error = models.CharField(max_length=500, blank=True, default="")

    class Meta:
        db_table = "outbox_events"
        ordering = ["id"]
        indexes = [models.Index(fields=["sent_at", "id"], name="idx_outbox_unsent")]

    def __str__(self):
        return f"{self.destination}:{self.event_id}"
