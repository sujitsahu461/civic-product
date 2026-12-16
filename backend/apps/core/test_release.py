from importlib import import_module
from types import SimpleNamespace
from unittest.mock import patch
import os
import sys

from django.core.exceptions import ImproperlyConfigured
from django.db import OperationalError
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.accounts.permissions import IsAuthorityOrSuperAdmin, IsSuperAdmin


class ReleaseTests(TestCase):
    def test_ready(self):
        with self.assertNumQueries(1):
            response = self.client.get("/readyz")
        self.assertEqual(response.json(), {"status": "ok"})
        self.assertIn("no-store", response["Cache-Control"])

    def test_dependency_failure_does_not_leak_or_break_liveness(self):
        with patch("apps.core.health.connection.cursor", side_effect=OperationalError("internal detail")):
            response = self.client.get("/readyz")
            self.assertEqual(response.status_code, 503)
            self.assertEqual(response.json(), {"status": "unavailable"})
            self.assertEqual(self.client.get("/healthz").status_code, 200)

    def test_staff_flag_does_not_grant_api_privileges(self):
        user = User.objects.create_user(email="staff@example.invalid", role="CITIZEN", is_staff=True)
        client = APIClient()
        client.force_authenticate(user=user)
        response = client.get("/api/v1/audit-logs/")
        self.assertEqual(response.status_code, 403)
        self.assertIn("no-store", response["Cache-Control"])
        self.assertEqual(response["X-Robots-Tag"], "noindex")
        request = SimpleNamespace(user=user)
        self.assertFalse(IsAuthorityOrSuperAdmin().has_permission(request, None))
        user.role = "AUTHORITY"
        self.assertFalse(IsSuperAdmin().has_permission(request, None))
        self.assertTrue(IsAuthorityOrSuperAdmin().has_permission(request, None))
        user.role = "SUPER_ADMIN"
        self.assertTrue(IsSuperAdmin().has_permission(request, None))

    def test_refuse_non_test_and_active_database_names(self):
        module = "config.settings.test_postgres"
        for name in ("production", "civicsetu_db", "test_current", "arbitrary", "test_" + "a" * 59):
            with self.subTest(name=name), patch.dict(os.environ, DB_NAME="test_current", TEST_DB_NAME=name):
                with patch.dict(sys.modules):
                    sys.modules.pop(module, None)
                    with self.assertRaises(ImproperlyConfigured):
                        import_module(module)

    def test_unconfigured_recovery_is_unavailable_for_everyone(self):
        User.objects.create_user(email="known@example.invalid")
        with self.settings(EMAIL_BACKEND="django.core.mail.backends.dummy.EmailBackend"):
            for email in ("known@example.invalid", "other@example.invalid"):
                response = self.client.post("/api/v1/auth/forgot-password/", {"email": email})
                self.assertEqual(response.status_code, 503)
                self.assertEqual(response.json(), {"detail": "Password recovery is temporarily unavailable."})

    def test_dashboard_query_budget(self):
        from apps.authority.services import AuthorityDashboardService
        from apps.complaints.models import Complaint
        from apps.complaints.serializers import ComplaintListSerializer
        from apps.complaints.services import ComplaintSearchService

        admin = User.objects.create_user(email="qa@example.invalid", role="SUPER_ADMIN")
        for number in range(5):
            Complaint.objects.create(citizen=admin, title=str(number), description="test", location_address="Test")
        with self.assertNumQueries(1):
            summary = AuthorityDashboardService.get_dashboard_summary(admin)
        self.assertEqual(summary["total_complaints"], 5)
        self.assertEqual(summary["pending"], 5)
        with self.assertNumQueries(3):
            data = ComplaintListSerializer(ComplaintSearchService.filter_complaints(admin), many=True).data
        self.assertEqual(len(data), 5)
