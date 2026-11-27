"""Load this service's part of a file written by tools/split_monolith_data.py.

Rows are matched on their public id, so running the import again changes nothing.
"""

import json

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.complaint_history.models import ComplaintHistory
from apps.complaint_images.models import ComplaintAttachment, ComplaintImage
from apps.complaints.models import Complaint
from apps.feedback.models import Feedback
from apps.userrefs.models import UserRef


class Command(BaseCommand):
    help = "Import complaints, evidence records, timeline and ratings from the monolith export."

    def add_arguments(self, parser):
        parser.add_argument("path")

    @transaction.atomic
    def handle(self, *args, **options):
        with open(options["path"], encoding="utf-8") as handle:
            data = json.load(handle)["grievance"]

        for row in data["users"]:
            UserRef.objects.sync(row)
        users = {str(u.public_id): u for u in UserRef.objects.all()}

        def load(model, rows, relations, stamps):
            for row in rows:
                row = dict(row)
                public_id = row.pop("public_id")
                for field, lookup in relations.items():
                    row[field] = lookup.get(row[field]) if row[field] else None
                times = {k: row.pop(k) for k in stamps}
                model.objects.update_or_create(public_id=public_id, defaults=row)
                model.objects.filter(public_id=public_id).update(**times)
            return len(rows)

        counts = {"complaints": load(
            Complaint, data["complaints"], {"citizen": users, "assigned_authority": users},
            ("created_at", "updated_at"),
        )}
        complaints = {str(c.public_id): c for c in Complaint.objects.all()}
        counts["images"] = load(ComplaintImage, data["images"], {"complaint": complaints}, ("uploaded_at",))
        counts["attachments"] = load(
            ComplaintAttachment, data["attachments"], {"complaint": complaints, "uploader": users}, ("uploaded_at",)
        )
        counts["history"] = load(
            ComplaintHistory, data["history"], {"complaint": complaints, "actor": users}, ("created_at",)
        )
        counts["feedback"] = load(
            Feedback, data["feedback"], {"complaint": complaints, "citizen": users}, ("created_at", "updated_at")
        )
        self.stdout.write(", ".join(f"{name}: {n}" for name, n in counts.items()) + ".")
        self.stdout.write("Evidence files are not in the export: copy the monolith's media folder into this service's media volume.")
