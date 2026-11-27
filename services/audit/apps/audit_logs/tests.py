import uuid

from django.conf import settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken

from apps.audit_logs.models import AuditAction, AuditLog
from apps.audit_logs.services import AuditLogService
from civic_common.enums import UserRole
from civic_common.testing import make_user


def _event(**overrides):
    event = {
        "event_id": str(uuid.uuid4()),
        "actor_id": str(uuid.uuid4()),
        "actor_email": "citizen_audit@example.com",
        "actor_role": "CITIZEN",
        "action": AuditAction.COMPLAINT_CREATED,
        "entity_type": "Complaint",
        "entity_id": "CMP-20260814-TEST",
        "ip_address": "192.168.1.50",
        "user_agent": "Mozilla/5.0 TestBrowser",
        "metadata": {"category": "ROAD", "priority": "HIGH"},
    }
    event.update(overrides)
    return event


class AuditLogServiceTests(APITestCase):
    def test_record_stores_the_event(self):
        entry = AuditLogService.record(_event())
        self.assertEqual(entry.actor_email, "citizen_audit@example.com")
        self.assertEqual(entry.actor_role, UserRole.CITIZEN)
        self.assertEqual(entry.action, AuditAction.COMPLAINT_CREATED)
        self.assertEqual(entry.entity_type, "Complaint")
        self.assertEqual(entry.entity_id, "CMP-20260814-TEST")
        self.assertEqual(entry.ip_address, "192.168.1.50")
        self.assertEqual(entry.user_agent, "Mozilla/5.0 TestBrowser")
        self.assertEqual(entry.metadata["category"], "ROAD")

    def test_same_event_twice_is_stored_once(self):
        event = _event()
        first = AuditLogService.record(event)
        second = AuditLogService.record(event)
        self.assertEqual(first.pk, second.pk)
        self.assertEqual(AuditLog.objects.count(), 1)

    def test_query_and_filter_logs(self):
        AuditLogService.record(_event(action=AuditAction.AUTH_LOGIN, entity_type="User", entity_id="1"))
        AuditLogService.record(_event(
            action=AuditAction.DEPARTMENT_CREATED, entity_type="Department", entity_id="2",
            actor_email="admin_audit@example.com", actor_role="SUPER_ADMIN",
        ))

        filtered = AuditLogService.query_logs({"action": AuditAction.AUTH_LOGIN})
        self.assertEqual(filtered.count(), 1)
        self.assertEqual(filtered.first().actor_email, "citizen_audit@example.com")

        search_res = AuditLogService.query_logs({"search": "Department"})
        self.assertEqual(search_res.count(), 1)

    def test_audit_summary(self):
        AuditLogService.record(_event(action=AuditAction.AUTH_LOGIN, entity_type="User"))
        summary = AuditLogService.get_audit_summary()
        self.assertEqual(summary["total_audit_events"], 1)
        self.assertEqual(summary["security_events_count"], 1)


class AuditIngestTests(APITestCase):
    url = "/internal/audit/"

    def test_ingest_requires_the_internal_token(self):
        self.assertEqual(self.client.post(self.url, _event(), format="json").status_code, status.HTTP_403_FORBIDDEN)
        response = self.client.post(self.url, _event(), format="json", HTTP_X_INTERNAL_TOKEN="wrong")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(AuditLog.objects.count(), 0)

    def test_a_user_token_cannot_ingest(self):
        self.client.force_authenticate(user=make_user(UserRole.SUPER_ADMIN))
        response = self.client.post(self.url, _event(), format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_ingest_stores_and_deduplicates(self):
        event = _event()
        headers = {"HTTP_X_INTERNAL_TOKEN": settings.INTERNAL_SERVICE_TOKEN}
        first = self.client.post(self.url, event, format="json", **headers)
        second = self.client.post(self.url, event, format="json", **headers)
        self.assertEqual(first.status_code, status.HTTP_201_CREATED)
        self.assertEqual(second.status_code, status.HTTP_201_CREATED)
        self.assertEqual(first.data["public_id"], second.data["public_id"])
        self.assertEqual(AuditLog.objects.count(), 1)

    def test_ingest_rejects_an_unknown_action(self):
        response = self.client.post(
            self.url, _event(action="NOT_AN_ACTION"), format="json",
            HTTP_X_INTERNAL_TOKEN=settings.INTERNAL_SERVICE_TOKEN,
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class AuditLogAPITests(APITestCase):
    def setUp(self):
        self.admin = make_user(UserRole.SUPER_ADMIN)
        self.citizen = make_user(UserRole.CITIZEN)
        self.authority = make_user(UserRole.AUTHORITY)
        self.log_entry = AuditLog.objects.create(
            actor_email=self.citizen.email,
            actor_role=UserRole.CITIZEN,
            action=AuditAction.COMPLAINT_CREATED,
            entity_type="Complaint",
            entity_id="CMP-20260814-APITEST",
            ip_address="127.0.0.1",
        )
        self.list_url = reverse("audit_logs:audit-logs-list")
        self.summary_url = reverse("audit_logs:audit-logs-summary")
        self.detail_url = reverse("audit_logs:audit-logs-detail", kwargs={"public_id": self.log_entry.public_id})

    def test_super_admin_can_view_audit_list(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertEqual(len(response.data["results"]), 1)

    def test_super_admin_can_view_detail_and_summary(self):
        self.client.force_authenticate(user=self.admin)

        res_detail = self.client.get(self.detail_url)
        self.assertEqual(res_detail.status_code, status.HTTP_200_OK)
        self.assertEqual(res_detail.data["entity_id"], "CMP-20260814-APITEST")

        res_summary = self.client.get(self.summary_url)
        self.assertEqual(res_summary.status_code, status.HTTP_200_OK)
        self.assertIn("total_audit_events", res_summary.data)

    def test_citizen_and_authority_forbidden(self):
        self.client.force_authenticate(user=self.citizen)
        self.assertEqual(self.client.get(self.list_url).status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(user=self.authority)
        self.assertEqual(self.client.get(self.list_url).status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthenticated_unauthorized(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_a_token_signed_by_identity_is_accepted_without_a_users_table(self):
        """The service trusts the token claims: role comes from the token, not a database."""
        token = AccessToken()
        token["user_id"] = str(uuid.uuid4())
        token["role"] = "SUPER_ADMIN"
        token["email"] = "admin@example.com"
        token["status"] = "ACTIVE"
        response = self.client.get(self.list_url, HTTP_AUTHORIZATION=f"Bearer {token}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        token["role"] = "CITIZEN"
        response = self.client.get(self.list_url, HTTP_AUTHORIZATION=f"Bearer {token}")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_a_token_with_a_bad_signature_is_rejected(self):
        token = str(AccessToken())[:-4] + "abcd"
        response = self.client.get(self.list_url, HTTP_AUTHORIZATION=f"Bearer {token}")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
