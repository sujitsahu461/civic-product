from django.conf import settings
from rest_framework_simplejwt.exceptions import InvalidToken

from apps.userrefs.models import UserRef
from civic_common.auth import USER_CLAIMS, ServiceJWTAuthentication
from civic_common.enums import UserStatus


class LocalUserJWTAuthentication(ServiceJWTAuthentication):
    """Verify Identity's token, then return this service's local row for that user.

    The row is created or refreshed from the token claims, so the role, status
    and name always match what Identity last signed.
    """

    def get_user(self, validated_token):
        try:
            data = {"public_id": validated_token[settings.SIMPLE_JWT.get("USER_ID_CLAIM", "user_id")]}
            data.update({claim: validated_token[claim] for claim in USER_CLAIMS if claim in validated_token})
            data["is_active"] = data.get("status", UserStatus.ACTIVE) == UserStatus.ACTIVE
            return UserRef.objects.sync(data)
        except (KeyError, ValueError, TypeError) as exc:
            raise InvalidToken("Token does not describe a user.") from exc
