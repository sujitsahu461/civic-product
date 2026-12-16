"""Bounded database storage for the free testing deployment."""
from pathlib import PurePath
from uuid import uuid4

from django.core import signing
from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from django.db import connection, transaction
from django.db.models import Sum
from django.http import FileResponse, Http404
from django.urls import reverse
from django.views.decorators.http import require_safe
from rest_framework.exceptions import ValidationError

from .models import HostedUpload

SALT = "civicsetu.hosted-upload"
CAPACITY = 100 * 1024 * 1024


class HostedMediaStorage(Storage):
    @transaction.atomic
    def _save(self, name, content):
        if content.size > 25 * 1024 * 1024:
            raise ValidationError("An upload cannot exceed 25 MB.")
        if connection.vendor == "postgresql":
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_advisory_xact_lock(58320017)")
        used = HostedUpload.objects.aggregate(total=Sum("size"))["total"] or 0
        if used + content.size > CAPACITY:
            raise ValidationError("Test upload storage is full. Try submitting without attachments.")
        key = uuid4().hex + PurePath(name).suffix.lower()[:10]
        content.seek(0)
        HostedUpload.objects.create(name=key, size=content.size, data=content.read())
        return key

    def _open(self, name, mode="rb"):
        return ContentFile(bytes(HostedUpload.objects.get(pk=name).data), name=name)

    def exists(self, name):
        return HostedUpload.objects.filter(pk=name).exists()

    def size(self, name):
        return HostedUpload.objects.values_list("size", flat=True).get(pk=name)

    def delete(self, name):
        HostedUpload.objects.filter(pk=name).delete()

    def url(self, name):
        ticket = signing.dumps(name, salt=SALT)
        return reverse("hosted-media", args=[ticket])


@require_safe
def serve_upload(request, ticket):
    try:
        name = signing.loads(ticket, salt=SALT, max_age=900)
        handle = HostedMediaStorage().open(name)
    except (signing.BadSignature, HostedUpload.DoesNotExist):
        raise Http404
    response = FileResponse(handle)
    if not response["Content-Type"].startswith(("image/", "audio/", "video/")) or "svg" in response["Content-Type"]:
        response["Content-Type"] = "application/octet-stream"
        response["Content-Disposition"] = "attachment"
    response["Cache-Control"] = "private, no-store"
    response["Content-Security-Policy"] = "default-src 'none'; sandbox"
    return response
