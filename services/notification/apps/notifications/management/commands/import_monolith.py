"""Load this service's part of a file written by tools/split_monolith_data.py.

Rows are matched on their public id, so running the import again changes nothing.
"""

import json

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.notifications.models import Notification


class Command(BaseCommand):
    help = "Import notifications from the monolith export."

    def add_arguments(self, parser):
        parser.add_argument("path")

    @transaction.atomic
    def handle(self, *args, **options):
        with open(options["path"], encoding="utf-8") as handle:
            rows = json.load(handle)["notification"]["notifications"]
        for row in rows:
            Notification.objects.update_or_create(public_id=row.pop("public_id"), defaults=row)
        self.stdout.write(f"Notifications: {len(rows)}.")
