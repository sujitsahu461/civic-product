"""Endpoints the other services call for user data. Internal token only."""

from django.contrib.auth import get_user_model
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import UserRole, UserStatus
from civic_common.auth import IsInternalService

User = get_user_model()

GUEST_CITIZEN_EMAIL = "guest_citizen@civicsetu.local"


def user_summary(user):
    """What another service may know about a user."""
    return {
        "public_id": str(user.public_id),
        "email": user.email,
        "full_name": user.full_name,
        "phone": user.phone or "",
        "role": user.role,
        "status": user.status,
        "is_active": bool(user.is_active and user.status == UserStatus.ACTIVE),
        "designation": user.designation,
        "profile_image": user.profile_image.url if user.profile_image else None,
    }


def get_guest_citizen():
    """The shared owner of complaints filed without signing in.

    It must never be usable as a real account (anyone signed in as it would see
    every guest complaint), so it is kept inactive with an unusable password:
    sign-in and password reset both refuse it. Guests follow their complaint by
    tracking code instead.
    """
    guest, _ = User.objects.get_or_create(
        email=GUEST_CITIZEN_EMAIL,
        defaults={
            "username": GUEST_CITIZEN_EMAIL,
            "full_name": "Resident Citizen",
            "role": UserRole.CITIZEN,
            "is_active": False,
            "status": UserStatus.INACTIVE,
        },
    )
    if guest.is_active or guest.has_usable_password() or guest.status != UserStatus.INACTIVE:
        guest.set_unusable_password()
        guest.is_active = False
        guest.status = UserStatus.INACTIVE
        guest.save(update_fields=["password", "is_active", "status", "updated_at"])
    return guest


class _InternalView(APIView):
    authentication_classes = []
    permission_classes = [IsInternalService]
    throttle_classes = []


class _LookupSerializer(serializers.Serializer):
    ids = serializers.ListField(child=serializers.UUIDField(), max_length=500)


@extend_schema(exclude=True)
class UserLookupView(_InternalView):
    """POST {"ids": [...]} -> summaries of the users that exist."""

    def post(self, request):
        serializer = _LookupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        users = User.objects.filter(public_id__in=serializer.validated_data["ids"])
        return Response([user_summary(u) for u in users])


@extend_schema(exclude=True)
class UserListView(_InternalView):
    """GET ?roles=AUTHORITY,SUPER_ADMIN&active=1 -> summaries of the users with those roles."""

    def get(self, request):
        roles = [r for r in request.query_params.get("roles", "").split(",") if r in UserRole.values]
        if not roles:
            return Response([])
        users = User.objects.filter(role__in=roles)
        if request.query_params.get("active", "1") == "1":
            users = users.filter(is_active=True, status=UserStatus.ACTIVE)
        return Response([user_summary(u) for u in users.order_by("id")])


@extend_schema(exclude=True)
class GuestUserView(_InternalView):
    def get(self, request):
        return Response(user_summary(get_guest_citizen()))
