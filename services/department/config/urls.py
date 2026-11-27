from django.urls import include, path

from civic_common.urls import common_urlpatterns

urlpatterns = [
    path("api/v1/departments/", include("apps.departments.urls")),
    # Called by the other services; never routed by the gateway.
    path("internal/", include("apps.departments.internal_urls")),
] + common_urlpatterns()
