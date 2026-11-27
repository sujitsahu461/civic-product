from django.urls import include, path

from apps.notifications.internal import NotificationIngestView
from civic_common.urls import common_urlpatterns

urlpatterns = [
    # Two public shapes, kept from the monolith: the citizen list and the officer workspace list.
    path("api/v1/notifications/", include("apps.notifications.urls")),
    path("api/v1/authority/notifications/", include("apps.notifications.workspace_urls")),
    # Called by the other services' outbox relays; never routed by the gateway.
    path("internal/notifications/", NotificationIngestView.as_view(), name="internal-notification-ingest"),
] + common_urlpatterns()
