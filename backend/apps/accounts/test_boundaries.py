import secrets
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from apps.accounts.services import TokenService


class AccountBoundaries(APITestCase):
    def setUp(self):
        self.admin = get_user_model().objects.create_superuser(
            email="review@example.org", password=secrets.token_urlsafe(20), full_name="Reviewer"
        )
        self.client.force_authenticate(self.admin)

    def test_staff_requires_password_valid_role_and_unique_phone(self):
        url = "/api/v1/users/create/"
        data = dict(email="new@example.org", full_name="New Officer", role="AUTHORITY")
        self.assertEqual(self.client.post(url, data).status_code, 400)
        data.update(password=secrets.token_urlsafe(24), phone="9991112222")
        self.assertEqual(self.client.post(url, dict(data, role="INVALID")).status_code, 400)
        self.assertEqual(self.client.post(url, data).status_code, 201)
        self.assertEqual(self.client.post(url, dict(data, email="other@example.org")).status_code, 400)

    def test_admin_cannot_lock_self_out(self):
        url = f"/api/v1/users/{self.admin.public_id}/"
        for payload in [{"is_active": False}, {"role": "CITIZEN"}, {"role": "unknown"}]:
            self.assertEqual(self.client.patch(url, payload, format="json").status_code, 400)
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active and self.admin.is_superuser)

    def test_rotation_and_suspension(self):
        original = TokenService.issue_tokens(self.admin)["refresh"]
        fresh = TokenService.refresh_tokens(original)["refresh"]
        self.assertNotEqual(original, fresh)
        with self.assertRaises(ValueError):
            TokenService.refresh_tokens(original)
        self.admin.is_active = False
        self.admin.save()
        with self.assertRaises(ValueError):
            TokenService.refresh_tokens(fresh)

    def test_recovery_requires_proof(self):
        self.client.force_authenticate(None)
        before = self.admin.password
        response = self.client.post("/api/v1/auth/reset-password/", {
            "email": self.admin.email, "new_password": secrets.token_urlsafe(20)
        })
        self.assertEqual(response.status_code, 400)
        self.admin.refresh_from_db()
        self.assertEqual(before, self.admin.password)
