"""Put the demonstration officer in the Road department.

    python manage.py seed_demo        (run Identity's seed_demo first; Identity must be running)
"""

from django.core.management.base import BaseCommand

from apps.departments.models import Department, DepartmentAuthority
from civic_common.clients import IdentityClient

OFFICER_EMAIL = "officer@civicsetu.gov.in"


class Command(BaseCommand):
    help = "Assign the demonstration officer to the Road department."

    def handle(self, *args, **options):
        officers = [u for u in IdentityClient.list_users(["AUTHORITY"]) if u["email"] == OFFICER_EMAIL]
        if not officers:
            self.stderr.write("Demo officer not found in Identity. Run its seed_demo first.")
            return
        road = Department.objects.get(name="Road")
        _, created = DepartmentAuthority.objects.get_or_create(
            department=road, user_id=officers[0]["public_id"],
            defaults={"designation": "Nodal Officer", "is_head": True},
        )
        self.stdout.write("Demo officer assigned to Road." if created else "Demo officer was already assigned.")
