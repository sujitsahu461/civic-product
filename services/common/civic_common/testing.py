"""Test helpers: users without a users table, and stand-ins for the other services.

``ServiceTestMixin`` replaces the HTTP clients in ``civic_common.clients`` with an
in-memory directory, so a service's tests run with no other service started.
"""

import uuid
from unittest import mock

from civic_common import clients
from civic_common.auth import ServiceUser
from civic_common.enums import UserRole, UserStatus


class FakeDirectory:
    """What the other services would know: users and officer departments."""

    def __init__(self):
        self.users = {}
        self.categories = {}       # user id -> set of categories
        self.assignments = {}      # user id -> list of assignment dicts
        self.guest = None

    def add_user(self, user, phone=""):
        self.users[str(user.public_id)] = {
            "public_id": str(user.public_id),
            "email": user.email,
            "full_name": user.full_name,
            "role": str(user.role),
            "status": str(user.status),
            "is_active": user.status == UserStatus.ACTIVE,
            "phone": phone,
        }
        return user

    # --- IdentityClient ---
    def lookup_users(self, public_ids):
        return {str(i): self.users[str(i)] for i in public_ids if i and str(i) in self.users}

    def get_user(self, public_id):
        return self.users.get(str(public_id))

    def list_users(self, roles, active_only=True):
        wanted = {str(r) for r in roles}
        return [u for u in self.users.values() if u["role"] in wanted and (u["is_active"] or not active_only)]

    def guest_user(self):
        if self.guest is None:
            self.guest = {
                "public_id": str(uuid.uuid4()), "email": "guest@civicsetu.internal", "full_name": "Guest Citizen",
                "role": "CITIZEN", "status": "INACTIVE", "is_active": False, "phone": "",
            }
            self.users[self.guest["public_id"]] = self.guest
        return self.guest

    # --- DepartmentClient ---
    def officer_scope(self, user_id):
        key = str(user_id)
        return {
            "categories": sorted(self.categories.get(key, set())),
            "has_departments": key in self.categories or key in self.assignments,
        }

    def officers_for_category(self, category):
        return [
            uid for uid, cats in self.categories.items()
            if str(category) in cats and self.users.get(uid, {}).get("is_active", True)
            and self.users.get(uid, {}).get("role", "AUTHORITY") == "AUTHORITY"
        ]

    def assignments_for_users(self, user_ids):
        return {str(i): list(self.assignments[str(i)]) for i in user_ids if str(i) in self.assignments}


def make_user(role=UserRole.CITIZEN, email=None, full_name=None, status=UserStatus.ACTIVE, **extra):
    """A signed-in user for tests (the object ServiceJWTAuthentication would build)."""
    public_id = uuid.uuid4()
    return ServiceUser(
        public_id=public_id,
        role=role,
        email=email or f"{str(role).lower()}-{public_id.hex[:8]}@example.com",
        full_name=full_name or f"Test {role}",
        status=status,
        **extra,
    )


class ServiceTestMixin:
    """Mix into a TestCase: gives ``self.directory`` and patches the service clients."""

    def setUp(self):
        super().setUp()
        self.directory = FakeDirectory()
        targets = [
            (clients.IdentityClient, ["lookup_users", "get_user", "list_users", "guest_user"]),
            (clients.DepartmentClient, ["officer_scope", "officers_for_category", "assignments_for_users"]),
        ]
        for cls, names in targets:
            for name in names:
                patcher = mock.patch.object(cls, name, side_effect=getattr(self.directory, name))
                patcher.start()
                self.addCleanup(patcher.stop)
        safe = mock.patch.object(clients.IdentityClient, "safe_lookup", side_effect=self.directory.lookup_users)
        safe.start()
        self.addCleanup(safe.stop)

    def make_user(self, role=UserRole.CITIZEN, categories=None, **kwargs):
        """Create a user and register them with the fake directory."""
        user = self.directory.add_user(make_user(role=role, **kwargs))
        if categories:
            self.directory.categories[str(user.public_id)] = {str(c) for c in categories}
        return user
