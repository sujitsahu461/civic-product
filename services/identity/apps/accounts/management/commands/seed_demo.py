"""Create the demonstration accounts (the same ones the monolith's seed script made).

    python manage.py seed_demo

Demo passwords are fixed and public: never run this against a real deployment.
"""

from django.core.management.base import BaseCommand

from apps.accounts.models import User, UserRole

# email, password, full name, role, phone, extra fields
ACCOUNTS = [
    ("superadmin@civicsetu.gov.in", "Admin@12345", "Platform Administrator", UserRole.SUPER_ADMIN, "9876543200",
     {"is_staff": True, "is_superuser": True}),
    ("citizen@civicsetu.gov.in", "Citizen@12345", "Aarav Sharma", UserRole.CITIZEN, "9876543210", {}),
    ("officer@civicsetu.gov.in", "Officer@12345", "Er. Rajesh Verma", UserRole.AUTHORITY, "9876543211",
     {"department": "Road"}),
    ("priya.citizen@civicsetu.local", "Citizen@12345", "Priya Nair", UserRole.CITIZEN, "9812345671",
     {"address": "Bhubaneswar, Odisha"}),
    ("amit.citizen@civicsetu.local", "Citizen@12345", "Amit Mohapatra", UserRole.CITIZEN, "9812345672",
     {"address": "Cuttack, Odisha"}),
    ("sunita.citizen@civicsetu.local", "Citizen@12345", "Sunita Swain", UserRole.CITIZEN, "9812345673",
     {"address": "Sambalpur, Odisha"}),
]


class Command(BaseCommand):
    help = "Create demonstration users (skips any that already exist)."

    def handle(self, *args, **options):
        created = 0
        for email, password, full_name, role, phone, extra in ACCOUNTS:
            if User.objects.filter(email=email).exists():
                continue
            if User.objects.filter(phone=phone).exists():
                phone = None
            User.objects.create_user(
                email=email, password=password, full_name=full_name, role=role, phone=phone, **extra
            )
            created += 1
        self.stdout.write(f"Demo users: {created} created, {len(ACCOUNTS) - created} already present.")
