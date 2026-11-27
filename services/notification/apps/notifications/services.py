import logging

from django.utils import timezone

from apps.notifications.models import Notification

logger = logging.getLogger(__name__)


class NotificationService:
    """Store and serve in-app notifications. Other services send them through their outbox."""

    @staticmethod
    def record(event):
        """Store one delivered event. Delivering the same event twice stores it once."""
        notif, created = Notification.objects.get_or_create(
            event_id=event["event_id"],
            defaults={
                "recipient_id": event["recipient_id"],
                "title": event["title"],
                "message": event["message"],
                "notification_type": event["notification_type"],
                "complaint_id": event.get("complaint_id"),
                "complaint_tracking_code": event.get("complaint_tracking_code") or "",
                "complaint_title": event.get("complaint_title") or "",
                "created_at": event.get("occurred_at") or timezone.now(),
            },
        )
        if created:
            logger.info("Notification stored for %s: %s", notif.recipient_id, notif.title)
        return notif

    @staticmethod
    def get_notifications(user, is_read=None):
        """Return the user's notifications, optionally filtered by read status."""
        qs = Notification.objects.filter(recipient_id=user.public_id)
        if is_read is not None:
            qs = qs.filter(is_read=is_read)
        return qs.order_by("-created_at")

    @staticmethod
    def mark_as_read(notification_ids, user):
        """Mark specific notifications as read for a user."""
        return Notification.objects.filter(
            public_id__in=notification_ids, recipient_id=user.public_id, is_read=False
        ).update(is_read=True)

    @staticmethod
    def mark_all_read(user):
        """Mark all unread notifications as read for a user."""
        return Notification.objects.filter(recipient_id=user.public_id, is_read=False).update(is_read=True)

    @staticmethod
    def get_unread_count(user):
        return Notification.objects.filter(recipient_id=user.public_id, is_read=False).count()
