"""A local copy of the user facts the Grievance service needs.

Users are owned by the Identity service. Grievance keeps one small row per
user it has dealt with (name, email, role, status), keyed by the user's public
UUID, so complaints can show and filter by who filed or handles them without
calling Identity on every request. There is no password here and no sign-in.

A row is refreshed from the token each time that user makes a request, and from
an Identity lookup when another user is referenced (assigning an officer,
choosing who to notify).
"""

import uuid

from django.db import models

from civic_common.clients import IdentityClient
from civic_common.enums import UserRole, UserStatus


class UserRefManager(models.Manager):
    def create_user(self, email, password=None, **extra):
        """Create a local user row (used by tests and the data-split tool). Passwords live in Identity."""
        extra.setdefault("status", UserStatus.ACTIVE)
        extra.setdefault("is_active", extra["status"] == UserStatus.ACTIVE)
        return self.create(email=email, **extra)

    def sync(self, data):
        """Create or update the local row from an Identity user summary (a dict)."""
        values = {
            "email": data.get("email") or "",
            "full_name": data.get("full_name") or "",
            "phone": data.get("phone") or "",
            "role": data.get("role") or UserRole.CITIZEN,
            "status": data.get("status") or UserStatus.ACTIVE,
            "is_active": bool(data.get("is_active", True)),
            "is_staff": bool(data.get("is_staff", False)),
            "is_superuser": bool(data.get("is_superuser", False)),
        }
        user, created = self.get_or_create(public_id=data["public_id"], defaults=values)
        if not created:
            changed = [f for f, v in values.items() if f in data and getattr(user, f) != v]
            if changed:
                for field in changed:
                    setattr(user, field, values[field])
                user.save(update_fields=changed + ["updated_at"])
        return user

    def resolve(self, public_id):
        """The user with this id as Identity knows them now, or None."""
        data = IdentityClient.get_user(public_id)
        return self.sync(data) if data else None

    def resolve_many(self, public_ids):
        """Local rows for the ids Identity knows, refreshed."""
        found = IdentityClient.lookup_users(public_ids)
        return [self.sync(data) for data in found.values()]

    def with_roles(self, roles, active_only=True):
        """Users with these roles according to Identity, as local rows."""
        return [self.sync(data) for data in IdentityClient.list_users(roles, active_only=active_only)]

    def guest(self):
        """The locked shared account that owns complaints filed without signing in."""
        return self.sync(IdentityClient.guest_user())


class UserRef(models.Model):
    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    email = models.EmailField(blank=True, default="")
    full_name = models.CharField(max_length=150, blank=True, default="")
    phone = models.CharField(max_length=20, blank=True, default="")
    role = models.CharField(max_length=30, choices=UserRole.choices, default=UserRole.CITIZEN)
    status = models.CharField(max_length=20, choices=UserStatus.choices, default=UserStatus.ACTIVE)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserRefManager()

    # Django treats this as the project's user model so the existing
    # ForeignKey(settings.AUTH_USER_MODEL) columns keep working. Nobody signs in here.
    USERNAME_FIELD = "public_id"
    REQUIRED_FIELDS = []
    is_authenticated = True
    is_anonymous = False

    class Meta:
        db_table = "user_refs"
        indexes = [models.Index(fields=["role"], name="idx_userref_role")]

    def __str__(self):
        return self.email or str(self.public_id)

    @property
    def is_citizen(self):
        return self.role == UserRole.CITIZEN

    @property
    def is_authority(self):
        return self.role == UserRole.AUTHORITY

    @property
    def is_super_admin(self):
        return self.role == UserRole.SUPER_ADMIN
