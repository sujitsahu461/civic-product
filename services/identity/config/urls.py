from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

from civic_common.urls import common_urlpatterns

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/users/", include("apps.users.urls")),
    # Called by the other services; never routed by the gateway.
    path("internal/users/", include("apps.accounts.internal_urls")),
    # Profile images. They are public by URL, as in the monolith.
    re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
] + common_urlpatterns()
