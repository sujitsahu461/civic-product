"""Tests for what Identity does for the other services: token claims and internal lookups."""

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

from apps.accounts.internal import GUEST_CITIZEN_EMAIL
from apps.accounts.models import UserRole, UserStatus
from apps.accounts.services import TokenService

User = get_user_model()
INTERNAL = {"HTTP_X_INTERNAL_TOKEN": settings.INTERNAL_SERVICE_TOKEN}


def _user(role=UserRole.CITIZEN, email="person@example.com", **extra):
    return User.objects.create_user(
        email=email, password="StrongPass123!", full_name="Test Person", role=role, **extra
    )


class TokenClaimTests(TestCase):
    def test_staff_flag_alone_has_no_api_grants(self):
        from types import SimpleNamespace
        from civic_common.auth import IsAuthorityOrSuperAdmin, IsSuperAdmin

        request = SimpleNamespace(user=_user(is_staff=True))
        self.assertFalse(IsSuperAdmin().has_permission(request, None))
        self.assertFalse(IsAuthorityOrSuperAdmin().has_permission(request, None))

    def test_access_token_names_the_user_by_public_id_and_carries_the_role(self):
        user = _user(UserRole.AUTHORITY)
        access = AccessToken(TokenService.issue_tokens(user)["access"])
        self.assertEqual(access["user_id"], str(user.public_id))
        self.assertEqual(access["role"], "AUTHORITY")
        self.assertEqual(access["email"], user.email)
        self.assertEqual(access["full_name"], "Test Person")
        self.assertEqual(access["status"], "ACTIVE")
        self.assertFalse(access["is_staff"])

    def test_refresh_picks_up_a_changed_role(self):
        user = _user(UserRole.SUPER_ADMIN, is_staff=True, is_superuser=True)
        tokens = TokenService.issue_tokens(user)
        user.role = UserRole.AUTHORITY
        user.is_staff = user.is_superuser = False
        user.save()

        access = AccessToken(TokenService.refresh_tokens(tokens["refresh"])["access"])
        self.assertEqual(access["role"], "AUTHORITY")
        self.assertFalse(access["is_staff"])
        self.assertFalse(access["is_superuser"])

    def test_refresh_is_refused_for_a_suspended_account(self):
        user = _user()
        tokens = TokenService.issue_tokens(user)
        user.status = UserStatus.SUSPENDED
        user.save()

        response = APIClient().post(reverse("auth-refresh"), {"refresh": tokens["refresh"]}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_refresh_is_refused_for_a_deleted_account(self):
        user = _user()
        tokens = TokenService.issue_tokens(user)
        user.delete()
        with self.assertRaises(ValueError):
            TokenService.refresh_tokens(tokens["refresh"])


class InternalUserEndpointTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.citizen = _user(UserRole.CITIZEN, "c@example.com")
        self.officer = _user(UserRole.AUTHORITY, "o@example.com")
        self.admin = _user(UserRole.SUPER_ADMIN, "a@example.com", is_staff=True, is_superuser=True)
        self.suspended = _user(UserRole.AUTHORITY, "s@example.com", status=UserStatus.SUSPENDED)

    def test_internal_endpoints_refuse_callers_without_the_internal_token(self):
        for method, url in (
            ("post", reverse("internal-user-lookup")),
            ("get", reverse("internal-user-list")),
            ("get", reverse("internal-user-guest")),
        ):
            self.assertEqual(getattr(self.client, method)(url).status_code, status.HTTP_403_FORBIDDEN, url)

        # A signed-in super admin is still not another service.
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            reverse("internal-user-lookup"), {"ids": [str(self.citizen.public_id)]}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_lookup_returns_known_users_and_skips_unknown_ids(self):
        response = self.client.post(
            reverse("internal-user-lookup"),
            {"ids": [str(self.citizen.public_id), "00000000-0000-0000-0000-000000000000"]},
            format="json", **INTERNAL,
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        row = response.data[0]
        self.assertEqual(row["public_id"], str(self.citizen.public_id))
        self.assertEqual(row["email"], "c@example.com")
        self.assertNotIn("password", row)

    def test_list_filters_by_role_and_active(self):
        response = self.client.get(reverse("internal-user-list"), {"roles": "AUTHORITY,SUPER_ADMIN"}, **INTERNAL)
        emails = {row["email"] for row in response.data}
        self.assertEqual(emails, {"o@example.com", "a@example.com"})

        everyone = self.client.get(
            reverse("internal-user-list"), {"roles": "AUTHORITY", "active": "0"}, **INTERNAL
        )
        self.assertEqual({row["email"] for row in everyone.data}, {"o@example.com", "s@example.com"})

    def test_guest_account_is_created_locked(self):
        response = self.client.get(reverse("internal-user-guest"), **INTERNAL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        guest = User.objects.get(email=GUEST_CITIZEN_EMAIL)
        self.assertEqual(response.data["public_id"], str(guest.public_id))
        self.assertFalse(guest.is_active)
        self.assertFalse(guest.has_usable_password())
        self.assertFalse(response.data["is_active"])
