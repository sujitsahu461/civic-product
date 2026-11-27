from django.conf import settings
from django.db import connection
from django.http import JsonResponse


def healthz(request):
    """Liveness and database check used by Docker and the gateway."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except Exception as exc:  # noqa: BLE001
        return JsonResponse({"service": settings.SERVICE_NAME, "status": "error", "detail": str(exc)}, status=503)
    return JsonResponse({"service": settings.SERVICE_NAME, "status": "ok"})
