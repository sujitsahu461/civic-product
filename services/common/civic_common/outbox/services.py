"""Write audit entries and notifications for other services through the outbox.

``AuditLogService`` and ``NotificationService`` keep the call shape the monolith
used, so business code changed very little when the services were split out.
"""

import logging
from typing import Any, Dict, Optional

import requests
from django.conf import settings
from django.utils import timezone

from civic_common.outbox.models import OutboxEvent

logger = logging.getLogger(__name__)


def emit(destination: str, payload: Dict[str, Any]) -> OutboxEvent:
    """Queue a message for another service. Joins the caller's database transaction."""
    return OutboxEvent.objects.create(destination=destination, payload=payload)


def deliver_pending(batch_size: int = 100) -> int:
    """Send unsent events in order. Returns how many were delivered."""
    delivered = 0
    events = list(OutboxEvent.objects.filter(sent_at__isnull=True).order_by("id")[:batch_size])
    for event in events:
        url = settings.OUTBOX_DESTINATIONS.get(event.destination)
        error = ""
        if not url:
            error = f"unknown destination {event.destination}"
        else:
            try:
                response = requests.post(
                    url,
                    json={"event_id": str(event.event_id), **event.payload},
                    headers={"X-Internal-Token": settings.INTERNAL_SERVICE_TOKEN},
                    timeout=settings.INTERNAL_HTTP_TIMEOUT,
                )
                if response.status_code >= 400:
                    error = f"{response.status_code}: {response.text[:300]}"
            except requests.RequestException as exc:
                error = str(exc)
        if error:
            OutboxEvent.objects.filter(pk=event.pk).update(attempts=event.attempts + 1, last_error=error[:500])
            logger.warning("Outbox delivery failed for %s: %s", event, error)
            # Keep order: stop at the first failure and retry on the next pass.
            break
        OutboxEvent.objects.filter(pk=event.pk).update(
            sent_at=timezone.now(), attempts=event.attempts + 1, last_error=""
        )
        delivered += 1
    return delivered


class AuditLogService:
    """Record an audit entry. The Audit service stores it."""

    @staticmethod
    def get_client_ip(request) -> Optional[str]:
        if not request:
            return None
        forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR")

    @classmethod
    def log_action(cls, action: str, entity_type: str, entity_id: str = "", actor=None,
                   request=None, metadata: Optional[Dict[str, Any]] = None) -> OutboxEvent:
        if not actor and request is not None and getattr(request, "user", None) is not None:
            if request.user.is_authenticated:
                actor = request.user

        actor_id, actor_email, actor_role = None, "system@civicsetu.internal", "SYSTEM"
        if actor and getattr(actor, "is_authenticated", False):
            actor_id = str(actor.public_id)
            actor_email = getattr(actor, "email", str(actor))
            actor_role = getattr(actor, "role", "USER")

        return emit("audit", {
            "actor_id": actor_id,
            "actor_email": actor_email,
            "actor_role": str(actor_role),
            "action": str(action),
            "entity_type": entity_type,
            "entity_id": str(entity_id),
            "ip_address": cls.get_client_ip(request),
            "user_agent": (request.META.get("HTTP_USER_AGENT", "")[:500] if request else ""),
            "metadata": metadata or {},
            "occurred_at": timezone.now().isoformat(),
        })

    @classmethod
    def safe_log(cls, action: str, entity_type: str, entity_id: str = "", actor=None,
                 request=None, metadata: Optional[Dict[str, Any]] = None) -> Optional[OutboxEvent]:
        """Like log_action, but never raises: a failed audit write must not break the user's action."""
        try:
            return cls.log_action(action=action, entity_type=entity_type, entity_id=entity_id,
                                  actor=actor, request=request, metadata=metadata)
        except Exception as exc:  # noqa: BLE001 - auditing must never break a request
            logger.error("Audit log write failed for %s on %s:%s: %s", action, entity_type, entity_id, exc)
            return None


class NotificationService:
    """Send an in-app notification. The Notification service stores and serves it."""

    @staticmethod
    def create_notification(recipient, title, message, notification_type, complaint=None) -> OutboxEvent:
        """``recipient`` is a user (anything with public_id) or a user UUID.

        ``complaint`` is anything with public_id, tracking_code and title (or None).
        """
        return emit("notification", {
            "recipient_id": str(getattr(recipient, "public_id", recipient)),
            "title": title,
            "message": message,
            "notification_type": str(notification_type),
            "complaint_id": str(complaint.public_id) if complaint is not None else None,
            "complaint_tracking_code": getattr(complaint, "tracking_code", "") if complaint is not None else "",
            "complaint_title": getattr(complaint, "title", "") if complaint is not None else "",
            "occurred_at": timezone.now().isoformat(),
        })
