"""URL patterns every service includes: health check, OpenAPI schema, Swagger UI."""

from django.conf import settings
from django.urls import path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerSplitView

from civic_common.health import healthz


def common_urlpatterns():
    name = settings.SERVICE_NAME
    return [
        path("healthz/", healthz, name="healthz"),
        path(f"api/schema/{name}/", SpectacularAPIView.as_view(), name="schema"),
        # The split view loads its start-up script from a URL instead of inline,
        # so it works under the Content-Security-Policy.
        path(f"api/docs/{name}/", SpectacularSwaggerSplitView.as_view(url_name="schema"), name="swagger-ui"),
    ]
