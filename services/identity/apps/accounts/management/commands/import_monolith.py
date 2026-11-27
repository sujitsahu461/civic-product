"""Load this service's part of a file written by tools/split_monolith_data.py.

Rows are matched on their public id, so running the import again changes nothing.
"""

import json

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.accounts.models import User


class Command(BaseCommand):
    help = "Import users from the monolith export."

    def add_arguments(self, parser):
        parser.add_argument("path")

    @transaction.atomic
    def handle(self, *args, **options):
        with open(options["path"], encoding="utf-8") as handle:
            users = json.load(handle)["identity"]["users"]
        created = 0
        for row in users:
            public_id = row.pop("public_id")
            row["phone"] = row["phone"] or None
            row["profile_image"] = row["profile_image"] or ""
            stamps = {k: row.pop(k) for k in ("created_at", "updated_at")}
            _, was_created = User.objects.update_or_create(public_id=public_id, defaults=row)
            # auto_now fields ignore values passed to save(); set the original times directly.
            User.objects.filter(public_id=public_id).update(**stamps)
            created += was_created
        self.stdout.write(f"Users: {len(users)} in file, {created} created. Password hashes kept, so passwords still work.")
