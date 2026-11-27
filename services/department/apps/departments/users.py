"""Users as the Department service sees them: looked up from Identity, never stored here."""

from civic_common.clients import IdentityClient
from civic_common.enums import UserRole


class UserRef:
    """A user summary returned by the Identity service."""

    __slots__ = ("public_id", "email", "full_name", "phone", "role", "is_active")

    def __init__(self, data):
        self.public_id = str(data["public_id"])
        self.email = data.get("email", "")
        self.full_name = data.get("full_name", "")
        self.phone = data.get("phone") or None
        self.role = data.get("role", "")
        self.is_active = bool(data.get("is_active", True))

    @property
    def is_active_officer(self):
        return self.is_active and self.role == UserRole.AUTHORITY

    def __str__(self):
        return self.email or self.public_id


def get_user(public_id):
    """One user, or None when Identity does not know the id."""
    data = IdentityClient.get_user(public_id)
    return UserRef(data) if data else None


def get_users(public_ids):
    """{uuid string: UserRef} for the ids Identity knows."""
    return {uid: UserRef(data) for uid, data in IdentityClient.lookup_users(public_ids).items()}
