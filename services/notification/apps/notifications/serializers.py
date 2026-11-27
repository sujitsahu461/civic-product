from rest_framework import serializers

from apps.notifications.models import Notification, NotificationType


class _NullIfBlank(serializers.CharField):
    """The monolith returned null when a notification had no complaint; keep that."""

    def to_representation(self, value):
        return value or None


class NotificationSerializer(serializers.ModelSerializer):
    """Shape of /api/v1/notifications/."""

    complaint = serializers.UUIDField(source="complaint_id", read_only=True)
    complaint_tracking_code = _NullIfBlank(read_only=True)
    complaint_title = _NullIfBlank(read_only=True)

    class Meta:
        model = Notification
        fields = (
            "public_id",
            "title",
            "message",
            "notification_type",
            "complaint",
            "complaint_tracking_code",
            "complaint_title",
            "is_read",
            "created_at",
        )
        read_only_fields = fields


class WorkspaceNotificationSerializer(serializers.ModelSerializer):
    """Shape of /api/v1/authority/notifications/."""

    complaint_tracking_code = _NullIfBlank(read_only=True)
    complaint_public_id = serializers.UUIDField(source="complaint_id", read_only=True)

    class Meta:
        model = Notification
        fields = (
            "public_id",
            "title",
            "message",
            "notification_type",
            "complaint_tracking_code",
            "complaint_public_id",
            "is_read",
            "created_at",
        )
        read_only_fields = fields


class MarkReadSerializer(serializers.Serializer):
    """Mark specific notifications as read."""

    notification_ids = serializers.ListField(child=serializers.UUIDField(), min_length=1)


class UnreadCountSerializer(serializers.Serializer):
    unread_count = serializers.IntegerField()


class NotificationIngestSerializer(serializers.Serializer):
    """One notification delivered by another service's outbox relay."""

    event_id = serializers.UUIDField()
    recipient_id = serializers.UUIDField()
    title = serializers.CharField(max_length=200)
    message = serializers.CharField()
    notification_type = serializers.ChoiceField(choices=NotificationType.choices)
    complaint_id = serializers.UUIDField(required=False, allow_null=True)
    complaint_tracking_code = serializers.CharField(required=False, allow_blank=True, max_length=30)
    complaint_title = serializers.CharField(required=False, allow_blank=True, max_length=200)
    occurred_at = serializers.DateTimeField(required=False)
