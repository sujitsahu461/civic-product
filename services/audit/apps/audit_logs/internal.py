from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit_logs.serializers import AuditIngestSerializer
from apps.audit_logs.services import AuditLogService
from civic_common.auth import IsInternalService


@extend_schema(exclude=True)
class AuditIngestView(APIView):
    """Receive one audit event from another service (internal only)."""

    authentication_classes = []
    permission_classes = [IsInternalService]
    throttle_classes = []

    def post(self, request):
        serializer = AuditIngestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        entry = AuditLogService.record(serializer.validated_data)
        return Response({"public_id": str(entry.public_id)}, status=status.HTTP_201_CREATED)
