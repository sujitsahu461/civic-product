from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.notifications.serializers import NotificationIngestSerializer
from apps.notifications.services import NotificationService
from civic_common.auth import IsInternalService


@extend_schema(exclude=True)
class NotificationIngestView(APIView):
    """Receive one notification from another service (internal only)."""

    authentication_classes = []
    permission_classes = [IsInternalService]
    throttle_classes = []

    def post(self, request):
        serializer = NotificationIngestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        notif = NotificationService.record(serializer.validated_data)
        return Response({"public_id": str(notif.public_id)}, status=status.HTTP_201_CREATED)
