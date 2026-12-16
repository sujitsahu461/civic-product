from drf_spectacular.utils import OpenApiParameter, extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.notifications.models import Notification
from apps.notifications.serializers import (
    MarkReadSerializer,
    NotificationSerializer,
    UnreadCountSerializer,
    WorkspaceNotificationSerializer,
)
from apps.notifications.services import NotificationService
from civic_common.auth import IsActiveUser


# --- /api/v1/notifications/ ---------------------------------------------------


class NotificationListView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Notifications"],
        responses={200: NotificationSerializer(many=True)},
        summary="List user notifications",
    )
    def get(self, request):
        notifications = NotificationService.get_notifications(request.user)[:50]
        return Response({
            "unread_count": NotificationService.get_unread_count(request.user),
            "notifications": NotificationSerializer(notifications, many=True).data,
        })


read_message = inline_serializer("ReadMessage", fields={"detail": serializers.CharField()})
read_result = inline_serializer("ReadResult", fields={"marked_read": serializers.IntegerField()})


class NotificationMarkReadView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(tags=["Notifications"], request=None, responses={200: read_message}, summary="Mark notification as read")
    def post(self, request, public_id):
        updated = Notification.objects.filter(
            public_id=public_id, recipient_id=request.user.public_id
        ).update(is_read=True)
        if not updated:
            return Response({"detail": "Notification not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response({"detail": "Notification marked as read."})


class NotificationMarkAllReadView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(tags=["Notifications"], request=None, responses={200: read_message}, summary="Mark all notifications as read")
    def post(self, request):
        count = NotificationService.mark_all_read(request.user)
        return Response({"detail": f"{count} notifications marked as read."})


# --- /api/v1/authority/notifications/ -----------------------------------------


class WorkspaceNotificationListView(ListAPIView):
    """List notifications for the authenticated user (paginated)."""

    permission_classes = [IsAuthenticated, IsActiveUser]
    serializer_class = WorkspaceNotificationSerializer

    @extend_schema(
        tags=["Notifications"],
        parameters=[OpenApiParameter(name="is_read", description="Filter: true/false", type=bool)],
        summary="List notifications",
        description="Returns paginated notifications for the user, optionally filtered by read/unread status.",
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        is_read_param = self.request.query_params.get("is_read")
        is_read = None
        if is_read_param is not None:
            is_read = is_read_param.lower() in ("true", "1", "yes")
        return NotificationService.get_notifications(self.request.user, is_read=is_read)


class WorkspaceUnreadCountView(APIView):
    permission_classes = [IsAuthenticated, IsActiveUser]

    @extend_schema(tags=["Notifications"], responses={200: UnreadCountSerializer}, summary="Unread notification count")
    def get(self, request):
        count = NotificationService.get_unread_count(request.user)
        return Response(UnreadCountSerializer({"unread_count": count}).data)


class WorkspaceMarkReadView(APIView):
    permission_classes = [IsAuthenticated, IsActiveUser]

    @extend_schema(
        tags=["Notifications"],
        request=MarkReadSerializer,
        responses={200: read_result},
        summary="Mark notifications as read",
    )
    def post(self, request):
        serializer = MarkReadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        updated = NotificationService.mark_as_read(serializer.validated_data["notification_ids"], request.user)
        return Response({"marked_read": updated})


class WorkspaceMarkAllReadView(APIView):
    permission_classes = [IsAuthenticated, IsActiveUser]

    @extend_schema(tags=["Notifications"], request=None, responses={200: read_result}, summary="Mark all notifications as read")
    def post(self, request):
        return Response({"marked_read": NotificationService.mark_all_read(request.user)})
