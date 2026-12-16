"""Authentication and permissions shared by the services.

Identity issues the JWTs. Every other service trusts the signature and builds
the request user from the token claims, without a users table of its own.
"""

import hmac
import uuid

from django.conf import settings
from drf_spectacular.extensions import OpenApiAuthenticationExtension
from rest_framework.permissions import BasePermission
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken

from civic_common.enums import UserRole, UserStatus

# Extra claims Identity puts in every access token.
USER_CLAIMS = ("role", "email", "full_name", "status", "is_staff", "is_superuser")


class ServiceUser:
    """A signed-in user as described by the token. Not a database row."""

    is_authenticated = True
    is_anonymous = False
    is_active = True

    def __init__(self, public_id, role=UserRole.CITIZEN, email="", full_name="",
                 status=UserStatus.ACTIVE, is_staff=False, is_superuser=False):
        self.public_id = public_id if isinstance(public_id, uuid.UUID) else uuid.UUID(str(public_id))
        self.id = self.pk = self.public_id
        self.role = role
        self.email = email
        self.full_name = full_name
        self.status = status
        self.is_staff = bool(is_staff)
        self.is_superuser = bool(is_superuser)

    @property
    def is_citizen(self):
        return self.role == UserRole.CITIZEN

    @property
    def is_authority(self):
        return self.role == UserRole.AUTHORITY

    @property
    def is_super_admin(self):
        return self.role == UserRole.SUPER_ADMIN

    def __str__(self):
        return self.email or str(self.public_id)

    def __eq__(self, other):
        return isinstance(other, ServiceUser) and other.public_id == self.public_id

    def __hash__(self):
        return hash(self.public_id)


class ServiceJWTAuthentication(JWTAuthentication):
    """Verify Identity's token and return a ServiceUser built from its claims."""

    def get_user(self, validated_token):
        try:
            public_id = validated_token[settings.SIMPLE_JWT.get("USER_ID_CLAIM", "user_id")]
            return ServiceUser(
                public_id=public_id,
                **{claim: validated_token[claim] for claim in USER_CLAIMS if claim in validated_token},
            )
        except (KeyError, ValueError, TypeError) as exc:
            raise InvalidToken("Token does not describe a user.") from exc


def _role(request):
    user = request.user
    if not user or not user.is_authenticated:
        return None
    return getattr(user, "role", None) or ""


class IsCitizen(BasePermission):
    message = "Citizen access is required."

    def has_permission(self, request, view):
        role = _role(request)
        return role is not None and (role == UserRole.CITIZEN or getattr(request.user, "is_superuser", False))


class IsAuthority(BasePermission):
    message = "Authority access is required."

    def has_permission(self, request, view):
        role = _role(request)
        return role is not None and (role == UserRole.AUTHORITY or getattr(request.user, "is_superuser", False))


class IsSuperAdmin(BasePermission):
    message = "Super admin access is required."

    def has_permission(self, request, view):
        role = _role(request)
        return role is not None and (
            role == UserRole.SUPER_ADMIN
            or getattr(request.user, "is_superuser", False)
            or getattr(request.user, "is_staff", False)
        )


class IsAuthorityOrSuperAdmin(BasePermission):
    message = "Authority or super admin access is required."

    def has_permission(self, request, view):
        role = _role(request)
        return role is not None and (
            role in {UserRole.AUTHORITY, UserRole.SUPER_ADMIN}
            or getattr(request.user, "is_superuser", False)
            or getattr(request.user, "is_staff", False)
        )


class IsActiveUser(BasePermission):
    """Denies access to suspended or inactive users."""

    message = "Your account is not active."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.status == UserStatus.ACTIVE


class IsInternalService(BasePermission):
    """Allows only calls from another CivicSetu service (shared secret header).

    The gateway never routes /internal/ paths, so this is a second line of defence.
    """

    message = "Internal service access only."

    def has_permission(self, request, view):
        expected = getattr(settings, "INTERNAL_SERVICE_TOKEN", "")
        supplied = request.headers.get("X-Internal-Token", "")
        return bool(expected) and hmac.compare_digest(str(supplied), str(expected))


# The service authenticates the same Bearer header as SimpleJWT but uses
# token claims instead of querying Identity for a local user record.
class ServiceJWTScheme(OpenApiAuthenticationExtension):
    target_class = ServiceJWTAuthentication
    match_subclasses = True
    name = "jwtAuth"

    def get_security_definition(self, auto_schema):
        return {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
