import uuid

from django.conf import settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.notifications.models import Notification, NotificationType
from apps.notifications.services import NotificationService
from civic_common.enums import UserRole, UserStatus
from civic_common.testing import make_user


def _event(recipient, **overrides):
    event = {
        "event_id": str(uuid.uuid4()),
        "recipient_id": str(recipient.public_id),
        "title": "Complaint update",
        "message": "Your complaint moved to In Progress.",
        "notification_type": NotificationType.STATUS_CHANGED,
        "complaint_id": str(uuid.uuid4()),
        "complaint_tracking_code": "CMP-20260814-ABCD",
        "complaint_title": "Pothole on Main Road",
    }
    event.update(overrides)
    return event


class NotificationServiceTests(APITestCase):
    def setUp(self):
        self.user = make_user(UserRole.AUTHORITY)

    def test_record_stores_a_notification(self):
        notif = NotificationService.record(_event(self.user))
        self.assertEqual(str(notif.recipient_id), str(self.user.public_id))
        self.assertFalse(notif.is_read)
        self.assertEqual(notif.complaint_tracking_code, "CMP-20260814-ABCD")

    def test_same_event_twice_is_stored_once(self):
        event = _event(self.user)
        NotificationService.record(event)
        NotificationService.record(event)
        self.assertEqual(Notification.objects.count(), 1)

    def test_get_notifications_filter_read(self):
        NotificationService.record(_event(self.user, title="Read"))
        unread = NotificationService.record(_event(self.user, title="Unread"))
        Notification.objects.exclude(pk=unread.pk).update(is_read=True)

        self.assertEqual(NotificationService.get_notifications(self.user, is_read=False).count(), 1)
        self.assertEqual(NotificationService.get_notifications(self.user, is_read=True).count(), 1)

    def test_mark_as_read_only_touches_own_notifications(self):
        mine = NotificationService.record(_event(self.user))
        other = NotificationService.record(_event(make_user(UserRole.AUTHORITY)))

        updated = NotificationService.mark_as_read([mine.public_id, other.public_id], self.user)
        self.assertEqual(updated, 1)
        other.refresh_from_db()
        self.assertFalse(other.is_read)

    def test_mark_all_read_and_unread_count(self):
        NotificationService.record(_event(self.user))
        NotificationService.record(_event(self.user))
        self.assertEqual(NotificationService.get_unread_count(self.user), 2)
        self.assertEqual(NotificationService.mark_all_read(self.user), 2)
        self.assertEqual(NotificationService.get_unread_count(self.user), 0)


class NotificationIngestTests(APITestCase):
    url = "/internal/notifications/"

    def setUp(self):
        self.user = make_user(UserRole.CITIZEN)

    def test_ingest_requires_the_internal_token(self):
        response = self.client.post(self.url, _event(self.user), format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.client.force_authenticate(user=make_user(UserRole.SUPER_ADMIN))
        response = self.client.post(self.url, _event(self.user), format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Notification.objects.count(), 0)

    def test_ingest_stores_and_deduplicates(self):
        event = _event(self.user)
        headers = {"HTTP_X_INTERNAL_TOKEN": settings.INTERNAL_SERVICE_TOKEN}
        self.assertEqual(self.client.post(self.url, event, format="json", **headers).status_code, 201)
        self.assertEqual(self.client.post(self.url, event, format="json", **headers).status_code, 201)
        self.assertEqual(Notification.objects.count(), 1)

    def test_ingest_without_a_complaint(self):
        event = _event(self.user, complaint_id=None, complaint_tracking_code="", complaint_title="",
                       notification_type=NotificationType.SYSTEM)
        response = self.client.post(self.url, event, format="json",
                                    HTTP_X_INTERNAL_TOKEN=settings.INTERNAL_SERVICE_TOKEN)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)


class NotificationAPITests(APITestCase):
    def setUp(self):
        self.citizen = make_user(UserRole.CITIZEN)
        self.other = make_user(UserRole.CITIZEN)
        self.mine = NotificationService.record(_event(self.citizen))
        self.plain = NotificationService.record(_event(
            self.citizen, complaint_id=None, complaint_tracking_code="", complaint_title="",
        ))
        self.theirs = NotificationService.record(_event(self.other))

    def test_list_requires_sign_in(self):
        self.assertEqual(self.client.get(reverse("notification-list")).status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_returns_only_own_notifications(self):
        self.client.force_authenticate(user=self.citizen)
        response = self.client.get(reverse("notification-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["unread_count"], 2)
        self.assertEqual(len(response.data["notifications"]), 2)
        by_id = {n["public_id"]: n for n in response.data["notifications"]}
        self.assertEqual(by_id[str(self.mine.public_id)]["complaint_tracking_code"], "CMP-20260814-ABCD")
        self.assertIsNone(by_id[str(self.plain.public_id)]["complaint_tracking_code"])
        self.assertIsNone(by_id[str(self.plain.public_id)]["complaint"])

    def test_mark_read_and_cannot_mark_someone_elses(self):
        self.client.force_authenticate(user=self.citizen)
        ok = self.client.post(reverse("notification-mark-read", kwargs={"public_id": self.mine.public_id}))
        self.assertEqual(ok.status_code, status.HTTP_200_OK)
        self.mine.refresh_from_db()
        self.assertTrue(self.mine.is_read)

        denied = self.client.post(reverse("notification-mark-read", kwargs={"public_id": self.theirs.public_id}))
        self.assertEqual(denied.status_code, status.HTTP_404_NOT_FOUND)
        self.theirs.refresh_from_db()
        self.assertFalse(self.theirs.is_read)

    def test_mark_all_read(self):
        self.client.force_authenticate(user=self.citizen)
        response = self.client.post(reverse("notification-mark-all-read"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Notification.objects.filter(recipient_id=self.citizen.public_id, is_read=False).count(), 0)
        self.assertEqual(Notification.objects.filter(recipient_id=self.other.public_id, is_read=False).count(), 1)


class WorkspaceNotificationAPITests(APITestCase):
    def setUp(self):
        self.officer = make_user(UserRole.AUTHORITY)
        self.n1 = NotificationService.record(_event(self.officer, notification_type=NotificationType.NEW_COMPLAINT))
        self.n2 = NotificationService.record(_event(self.officer))
        self.client.force_authenticate(user=self.officer)

    def test_list_is_paginated_and_filters_by_read(self):
        response = self.client.get(reverse("authority-notification-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)
        self.assertIn("complaint_public_id", response.data["results"][0])

        Notification.objects.filter(pk=self.n1.pk).update(is_read=True)
        unread = self.client.get(reverse("authority-notification-list"), {"is_read": "false"})
        self.assertEqual(unread.data["count"], 1)

    def test_unread_count_mark_read_and_mark_all(self):
        self.assertEqual(self.client.get(reverse("authority-notification-unread-count")).data["unread_count"], 2)

        marked = self.client.post(
            reverse("authority-notification-mark-read"),
            {"notification_ids": [str(self.n1.public_id)]}, format="json",
        )
        self.assertEqual(marked.data["marked_read"], 1)

        self.assertEqual(self.client.post(reverse("authority-notification-mark-all-read")).data["marked_read"], 1)
        self.assertEqual(self.client.get(reverse("authority-notification-unread-count")).data["unread_count"], 0)

    def test_suspended_user_is_refused(self):
        self.client.force_authenticate(user=make_user(UserRole.AUTHORITY, status=UserStatus.SUSPENDED))
        response = self.client.get(reverse("authority-notification-list"))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
