import logging

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from civic_common.clients import ServiceUnavailable

logger = logging.getLogger(__name__)


def exception_handler(exc, context):
    """DRF handler that turns a failed call to another service into a clean 503."""
    if isinstance(exc, ServiceUnavailable):
        logger.error("Dependency unavailable: %s", exc)
        return Response(
            {"detail": "Part of the service is temporarily unavailable. Please try again."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    return drf_exception_handler(exc, context)
