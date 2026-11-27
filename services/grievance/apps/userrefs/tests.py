"""The Grievance service has no sign-in: it trusts Identity's token and keeps a local copy of the user."""

import uuid

from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

from apps.userrefs.models import UserRef


def _token(**claims):
    token = AccessToken()
    token["user_id"] = str(claims.pop("user_id", uuid.uuid4()))
    for key, value in {"role": "CITIZEN", "email": "c@example.com", "full_name": "Asha Rao",
                       "status": "ACTIVE", **claims}.items():
        token[key] = value
    return token


class TokenUserTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = reverse("complaint-list")

    def test_first_request_creates_the_local_user_row_from_the_token(self):
        user_id = uuid.uuid4()
        response = self.client.get(self.url, HTTP_AUTHORIZATION=f"Bearer {_token(user_id=user_id)}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ref = UserRef.objects.get(public_id=user_id)
        self.assertEqual((ref.email, ref.full_name, ref.role), ("c@example.com", "Asha Rao", "CITIZEN"))

    def test_a_later_token_updates_the_row_instead_of_adding_one(self):
        user_id = uuid.uuid4()
        self.client.get(self.url, HTTP_AUTHORIZATION=f"Bearer {_token(user_id=user_id)}")
        promoted = _token(user_id=user_id, role="AUTHORITY", full_name="Asha R.")
        self.client.get(self.url, HTTP_AUTHORIZATION=f"Bearer {promoted}")
        self.assertEqual(UserRef.objects.filter(public_id=user_id).count(), 1)
        ref = UserRef.objects.get(public_id=user_id)
        self.assertEqual((ref.role, ref.full_name), ("AUTHORITY", "Asha R."))

    def test_a_suspended_user_is_refused(self):
        response = self.client.get(self.url, HTTP_AUTHORIZATION=f"Bearer {_token(status='SUSPENDED')}")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_a_forged_token_is_refused(self):
        forged = str(_token(role="SUPER_ADMIN"))[:-6] + "AAAAAA"
        response = self.client.get(self.url, HTTP_AUTHORIZATION=f"Bearer {forged}")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(UserRef.objects.count(), 0)

    def test_no_token_is_refused(self):
        self.assertEqual(self.client.get(self.url).status_code, status.HTTP_401_UNAUTHORIZED)
