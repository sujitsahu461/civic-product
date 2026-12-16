"""Dependency readiness is distinct from process liveness."""
from django.db import DatabaseError, connection
from django.http import JsonResponse
from django.utils.cache import patch_cache_control
from django.views.decorators.http import require_safe


@require_safe
def readiness(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except DatabaseError:
        return JsonResponse({"status": "unavailable"}, status=503)
    return JsonResponse({"status": "ok"})


def private_responses(get_response):
    def middleware(request):
        response = get_response(request)
        if request.path_info.startswith(("/api/", "/admin/", "/media/signed/", "/readyz", "/healthz")):
            patch_cache_control(response, private=True, no_store=True)
            response["X-Robots-Tag"] = "noindex"
        return response

    return middleware
