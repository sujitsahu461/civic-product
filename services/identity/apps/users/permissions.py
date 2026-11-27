from rest_framework.permissions import BasePermission

from civic_common.auth import IsActiveUser

__all__ = ["IsActiveUser", "IsProfileOwner"]


class IsProfileOwner(BasePermission):
    """Object-level permission: allows access only if the request user owns the profile."""

    message = "You can only access your own profile."

    def has_object_permission(self, request, view, obj):
        return obj.public_id == request.user.public_id
