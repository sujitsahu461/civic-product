"""Tests for what Department does for the other services: routing rules and internal lookups."""

from django.conf import settings
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.departments.models import Department, DepartmentAuthority
from apps.departments.routing import categories_for_department_name, categories_for_user, officers_for_category
from civic_common.enums import UserRole, UserStatus
from civic_common.outbox.models import OutboxEvent
from civic_common.testing import ServiceTestMixin

INTERNAL = {"HTTP_X_INTERNAL_TOKEN": settings.INTERNAL_SERVICE_TOKEN}


class RoutingRuleTests(ServiceTestMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.water = Department.objects.get(name="Water")
        self.power = Department.objects.get(name="Electricity")
        self.officer = self.make_user(UserRole.AUTHORITY)
        DepartmentAuthority.objects.create(department=self.water, user_id=self.officer.public_id)

    def test_department_name_decides_the_categories(self):
        self.assertEqual(categories_for_department_name("Water Supply & Sewerage"), {"WATER", "DRAINAGE"})
        self.assertEqual(categories_for_department_name("Electricity"), {"ELECTRICITY", "STREET_LIGHT"})
        self.assertEqual(categories_for_department_name("Culture"), set())

    def test_categories_for_user_combines_all_departments(self):
        self.assertEqual(categories_for_user(self.officer.public_id), {"WATER"})
        DepartmentAuthority.objects.create(department=self.power, user_id=self.officer.public_id)
        self.assertEqual(categories_for_user(self.officer.public_id), {"WATER", "ELECTRICITY", "STREET_LIGHT"})

    def test_officers_for_category_skips_suspended_and_non_officers(self):
        suspended = self.make_user(UserRole.AUTHORITY, status=UserStatus.SUSPENDED)
        demoted = self.make_user(UserRole.CITIZEN)
        gone_id = "11111111-1111-1111-1111-111111111111"  # no longer known to Identity
        for user_id in (suspended.public_id, demoted.public_id, gone_id):
            DepartmentAuthority.objects.create(department=self.water, user_id=user_id)

        self.assertEqual(officers_for_category("WATER"), [str(self.officer.public_id)])
        self.assertEqual(officers_for_category("ROAD"), [])


class InternalEndpointTests(ServiceTestMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.client = APIClient()
        self.water = Department.objects.get(name="Water")
        self.officer = self.make_user(UserRole.AUTHORITY)
        DepartmentAuthority.objects.create(
            department=self.water, user_id=self.officer.public_id, designation="Inspector", is_head=True
        )

    def test_internal_endpoints_refuse_callers_without_the_internal_token(self):
        urls = [
            ("get", reverse("internal-user-categories", kwargs={"user_id": self.officer.public_id})),
            ("get", reverse("internal-category-officers", kwargs={"category": "WATER"})),
            ("post", reverse("internal-user-assignments")),
        ]
        for method, url in urls:
            self.assertEqual(getattr(self.client, method)(url).status_code, status.HTTP_403_FORBIDDEN, url)
        self.client.force_authenticate(user=self.make_user(UserRole.SUPER_ADMIN))
        for method, url in urls:
            self.assertEqual(getattr(self.client, method)(url).status_code, status.HTTP_403_FORBIDDEN, url)

    def test_user_categories(self):
        url = reverse("internal-user-categories", kwargs={"user_id": self.officer.public_id})
        self.assertEqual(self.client.get(url, **INTERNAL).data, {"categories": ["WATER"], "has_departments": True})
        nobody = reverse("internal-user-categories", kwargs={"user_id": "33333333-3333-3333-3333-333333333333"})
        self.assertEqual(self.client.get(nobody, **INTERNAL).data, {"categories": [], "has_departments": False})

    def test_category_officers(self):
        url = reverse("internal-category-officers", kwargs={"category": "WATER"})
        self.assertEqual(self.client.get(url, **INTERNAL).data, {"user_ids": [str(self.officer.public_id)]})

    def test_user_assignments(self):
        other = self.make_user(UserRole.AUTHORITY)
        response = self.client.post(
            reverse("internal-user-assignments"),
            {"ids": [str(self.officer.public_id), str(other.public_id)]}, format="json", **INTERNAL,
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(list(response.data.keys()), [str(self.officer.public_id)])
        row = response.data[str(self.officer.public_id)][0]
        self.assertEqual(row["department_name"], "Water")
        self.assertEqual(row["designation"], "Inspector")
        self.assertTrue(row["is_head"])


class AuditOutboxTests(ServiceTestMixin, TestCase):
    def test_creating_a_department_queues_an_audit_entry(self):
        admin = self.make_user(UserRole.SUPER_ADMIN)
        client = APIClient()
        client.force_authenticate(user=admin)
        response = client.post(reverse("department-create"), {"name": "Parks and Gardens"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        event = OutboxEvent.objects.get(destination="audit")
        self.assertEqual(event.payload["action"], "DEPARTMENT_CREATED")
        self.assertEqual(event.payload["actor_id"], str(admin.public_id))
        self.assertEqual(event.payload["actor_role"], "SUPER_ADMIN")
        self.assertEqual(event.payload["entity_id"], response.data["public_id"])

    def test_assigning_an_unknown_user_is_rejected(self):
        client = APIClient()
        client.force_authenticate(user=self.make_user(UserRole.SUPER_ADMIN))
        water = Department.objects.get(name="Water")
        response = client.post(
            reverse("department-authority-assign", kwargs={"public_id": water.public_id}),
            {"user_public_id": "22222222-2222-2222-2222-222222222222"}, format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(DepartmentAuthority.objects.count(), 0)
