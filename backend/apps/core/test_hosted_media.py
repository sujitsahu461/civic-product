from unittest.mock import patch

from django.core.files.base import ContentFile
from django.test import TestCase
from rest_framework.exceptions import ValidationError

from .hosted_media import HostedMediaStorage


class HostedMediaTests(TestCase):
    def setUp(self):
        self.store = HostedMediaStorage()
        self.name = self.store.save("evidence/test.jpg", ContentFile(b"abc"))
        self.url = self.store.url(self.name)

    def test_signed_read_and_delete(self):
        self.assertNotIn("test.jpg", self.url)
        response = self.client.get(self.url)
        self.assertEqual(response["Cache-Control"], "private, no-store")
        self.assertEqual(b"".join(response.streaming_content), b"abc")
        self.store.delete(self.name)
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_invalid_and_expired(self):
        self.assertEqual(self.client.get(self.url + "x").status_code, 404)
        with patch("django.core.signing.time.time", return_value=5000000000):
            self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_quota(self):
        with patch("apps.core.hosted_media.CAPACITY", 4), self.assertRaises(ValidationError):
            self.store.save("second.jpg", ContentFile(b"def"))
