from django.urls import include, path

from apps.audit_logs.internal import AuditIngestView
from civic_common.urls import common_urlpatterns

urlpatterns = [
    path("api/v1/audit-logs/", include("apps.audit_logs.urls")),
    # Called by the other services' outbox relays; never routed by the gateway.
    path("internal/audit/", AuditIngestView.as_view(), name="internal-audit-ingest"),
] + common_urlpatterns()
