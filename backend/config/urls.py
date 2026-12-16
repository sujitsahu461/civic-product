from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerSplitView
from django.views.generic import RedirectView, TemplateView



from django.views.static import serve
from django.http import Http404, JsonResponse
from apps.core.hosted_media import serve_upload
from apps.core.health import readiness


# React SPA catch-all view — serves the built React index.html for any route
# that isn't an API, admin, or schema endpoint.
react_spa = TemplateView.as_view(template_name='index.html')
if getattr(settings, "EXTERNAL_FRONTEND", False):
    react_spa = RedirectView.as_view(url=settings.FRONTEND_URL, permanent=False)
elif settings.DEBUG and not (settings.BASE_DIR / "templates" / "index.html").exists():
    # A source checkout runs the SPA separately under Vite.
    react_spa = RedirectView.as_view(url="http://127.0.0.1:5173/%(route)s", permanent=False)


def root_asset_view(request, path):
    """
    Serve static assets requested from root (e.g. /civic-hero-city.jpg, /civicsetu-logo.png, /favicon.ico)
    directly from the static directory instead of returning index.html.
    """
    static_file = settings.BASE_DIR / "static" / path
    if static_file.exists() and static_file.is_file():
        return serve(request, path, document_root=str(settings.BASE_DIR / "static"))
    raise Http404


urlpatterns = [
    path("media/signed/<str:ticket>", serve_upload, name="hosted-media"),
    path("readyz", readiness),
    path("healthz", lambda request: JsonResponse({"status": "ok"})),
    # Django Admin
    path("admin/", admin.site.urls),

    # REST API endpoints — All Platform Modules Active
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/users/", include("apps.users.urls")),
    path("api/v1/departments/", include("apps.departments.urls")),
    path("api/v1/complaints/", include("apps.complaints.urls")),
    path("api/v1/notifications/", include("apps.notifications.urls")),
    path("api/v1/authority/", include("apps.authority.urls")),
    path("api/v1/feedback/", include("apps.feedback.urls")),
    path("api/v1/audit-logs/", include("apps.audit_logs.urls")),

    # API Schema & Swagger Docs
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    # Split view loads its start-up script from a URL instead of inline, so it
    # works under the Content-Security-Policy.
    path("api/docs/", SpectacularSwaggerSplitView.as_view(url_name="schema"), name="swagger-ui"),

    # Direct root asset handler for images, icons, and static documents
    re_path(r"^(?P<path>[^/]+\.(?:png|jpg|jpeg|svg|webp|ico|gif|json|xml|txt))$", root_asset_view),

    # ↓ React SPA catch-all — MUST be last.
    re_path(r"^(?!(?:api|admin|media|static|assets|internal)(?:/|$))(?!.*\.[^/]+$)(?P<route>.*)$", react_spa, name="react-spa"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
