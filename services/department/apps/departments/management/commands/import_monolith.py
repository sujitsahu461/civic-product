"""Load this service's part of a file written by tools/split_monolith_data.py.

Rows are matched on their public id, so running the import again changes nothing.
"""

import json

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.departments.models import Department, DepartmentAuthority


class Command(BaseCommand):
    help = "Import departments and officer assignments from the monolith export."

    def add_arguments(self, parser):
        parser.add_argument("path")

    @transaction.atomic
    def handle(self, *args, **options):
        with open(options["path"], encoding="utf-8") as handle:
            data = json.load(handle)["department"]
        for row in data["departments"]:
            stamps = {k: row.pop(k) for k in ("created_at", "updated_at")}
            # The service seeds the five default departments itself; adopt the monolith's ids for them.
            department = Department.objects.filter(name=row["name"]).first()
            if department is None:
                department = Department.objects.create(**row)
            else:
                for field, value in row.items():
                    setattr(department, field, value)
                department.save()
            Department.objects.filter(pk=department.pk).update(**stamps)
        for row in data["authorities"]:
            department = Department.objects.get(public_id=row["department"])
            assigned_at = row.pop("assigned_at")
            assignment, _ = DepartmentAuthority.objects.update_or_create(
                department=department, user_id=row["user_id"],
                defaults={"designation": row["designation"], "is_head": row["is_head"]},
            )
            DepartmentAuthority.objects.filter(pk=assignment.pk).update(assigned_at=assigned_at)
        self.stdout.write(f"Departments: {len(data['departments'])}, assignments: {len(data['authorities'])}.")
