"""Test support for the Grievance service.

The tests came from the monolith, where users, departments, notifications and
audit logs were tables in the same database. Here they belong to other
services, so this module stands in for those services:

- Identity is answered from the local ``user_refs`` table (tests create users there).
- Department is answered from an in-memory registry filled through the
  ``Department`` / ``DepartmentAuthority`` stand-ins below.
- ``Notification`` and ``AuditLog`` read the outbox, which is where this
  service puts what it sends to the Notification and Audit services.

``GrievanceTestRunner`` installs the stand-ins for the whole test run.
"""

import uuid
from types import SimpleNamespace
from unittest import mock

from django.test.runner import DiscoverRunner

from civic_common import clients
from civic_common.outbox.models import OutboxEvent
from civic_common.routing import categories_for_department_name

GUEST_EMAIL = "guest_citizen@civicsetu.local"

# user public id (str) -> set of department names the officer belongs to
_assignments = {}


# --------------------------------------------------------------------------- Department stand-ins


class _DepartmentManager:
    def create(self, name, **_):
        return SimpleNamespace(name=name, public_id=uuid.uuid4())

    def get_or_create(self, name, **_):
        return self.create(name), True


class Department:
    objects = _DepartmentManager()


class _DepartmentAuthorityManager:
    def create(self, department, user, **_):
        _assignments.setdefault(str(user.public_id), set()).add(department.name)
        return SimpleNamespace(department=department, user=user)

    def get_or_create(self, department, user, **_):
        return self.create(department, user), True


class DepartmentAuthority:
    objects = _DepartmentAuthorityManager()


def _categories(user_id):
    categories = set()
    for name in _assignments.get(str(user_id), ()):
        categories |= categories_for_department_name(name)
    return categories


# --------------------------------------------------------------------------- fake service clients


def _summary(user):
    return {
        "public_id": str(user.public_id), "email": user.email, "full_name": user.full_name,
        "phone": user.phone, "role": user.role, "status": user.status, "is_active": user.is_active,
    }


def _lookup_users(public_ids):
    from apps.userrefs.models import UserRef

    rows = UserRef.objects.filter(public_id__in=[i for i in public_ids if i])
    return {str(u.public_id): _summary(u) for u in rows}


def _get_user(public_id):
    return _lookup_users([public_id]).get(str(public_id))


def _list_users(roles, active_only=True):
    from apps.userrefs.models import UserRef

    rows = UserRef.objects.filter(role__in=[str(r) for r in roles])
    if active_only:
        rows = rows.filter(is_active=True)
    return [_summary(u) for u in rows.order_by("id")]


def _guest_user():
    from apps.userrefs.models import UserRef

    guest, _ = UserRef.objects.get_or_create(
        email=GUEST_EMAIL,
        defaults={"full_name": "Resident Citizen", "role": "CITIZEN", "status": "INACTIVE", "is_active": False},
    )
    return _summary(guest)


def _officer_scope(user_id):
    return {"categories": sorted(_categories(user_id)), "has_departments": str(user_id) in _assignments}


def _officers_for_category(category):
    from apps.userrefs.models import UserRef

    ids = [uid for uid in _assignments if str(category) in _categories(uid)]
    rows = UserRef.objects.filter(public_id__in=ids, role="AUTHORITY", is_active=True)
    return [str(u.public_id) for u in rows]


_PATCHES = [
    (clients.IdentityClient, "lookup_users", _lookup_users),
    (clients.IdentityClient, "get_user", _get_user),
    (clients.IdentityClient, "safe_lookup", _lookup_users),
    (clients.IdentityClient, "list_users", _list_users),
    (clients.IdentityClient, "guest_user", _guest_user),
    (clients.DepartmentClient, "officer_scope", _officer_scope),
    (clients.DepartmentClient, "officers_for_category", _officers_for_category),
]


class GrievanceTestRunner(DiscoverRunner):
    def setup_test_environment(self, **kwargs):
        super().setup_test_environment(**kwargs)
        self._patchers = [mock.patch.object(cls, name, side_effect=fn) for cls, name, fn in _PATCHES]
        for patcher in self._patchers:
            patcher.start()

    def teardown_test_environment(self, **kwargs):
        for patcher in self._patchers:
            patcher.stop()
        super().teardown_test_environment(**kwargs)


# --------------------------------------------------------------------------- outbox readers


def _public_id(value):
    return str(getattr(value, "public_id", value))


class _Results(list):
    def exists(self):
        return bool(self)

    def count(self):
        return len(self)

    def first(self):
        return self[0] if self else None

    def get(self):
        if len(self) != 1:
            raise AssertionError(f"expected exactly one outbox event, found {len(self)}")
        return self[0]


class _OutboxReader:
    destination = None
    # filter keyword -> payload key, for keywords whose value is a model instance
    relations = {}

    def filter(self, **filters):
        matches = _Results()
        for event in OutboxEvent.objects.filter(destination=self.destination).order_by("id"):
            payload = event.payload
            for key, wanted in filters.items():
                if key in self.relations:
                    if payload.get(self.relations[key]) != _public_id(wanted):
                        break
                elif str(payload.get(key)) != str(wanted):
                    break
            else:
                matches.append(SimpleNamespace(**payload))
        return matches

    def get(self, **filters):
        return self.filter(**filters).get()

    def all(self):
        return self.filter()

    def count(self):
        return len(self.filter())


class _NotificationReader(_OutboxReader):
    destination = "notification"
    relations = {"recipient": "recipient_id", "complaint": "complaint_id"}


class _AuditReader(_OutboxReader):
    destination = "audit"
    relations = {"actor": "actor_id"}


class Notification:
    """Notifications this service has queued for the Notification service."""

    objects = _NotificationReader()


class AuditLog:
    """Audit entries this service has queued for the Audit service."""

    objects = _AuditReader()
