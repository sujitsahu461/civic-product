from django.conf import settings
from django.urls import include, path, re_path
from django.views.static import serve

from civic_common.urls import common_urlpatterns

urlpatterns = [
    path("api/v1/complaints/", include("apps.complaints.urls")),
    path("api/v1/feedback/", include("apps.feedback.urls")),
    # Officer workspace. Its notification endpoints are served by the Notification service.
    path("api/v1/authority/", include("apps.authority.urls")),
    # Evidence files. They are reachable by URL once known, as in the monolith.
    re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
] + common_urlpatterns()
