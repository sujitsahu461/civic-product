import warnings

from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase

from config.settings.database import postgres_config


class RenderDatabaseTests(SimpleTestCase):
    def test_neon_copy_formats(self):
        uri = "postgresql://owner:p%40ss@db.example.org/neondb?sslmode=require&channel_binding=require"
        for value in (uri, f"'{uri}'", f"DATABASE_URL='{uri}'", f'export DATABASE_URL="{uri}"', f"psql '{uri}'"):
            with self.subTest(value=value):
                config = postgres_config(value)
                self.assertEqual(config["HOST"], "db.example.org")
                self.assertEqual(config["PASSWORD"], "p@ss")
                self.assertEqual(config["OPTIONS"]["channel_binding"], "require")
                self.assertEqual(config["OPTIONS"]["sslmode"], "require")

    def test_invalid_value_does_not_leak(self):
        for value in ("", "not-a-url", "DATABASE_URL='postgresql://user:private@host/db", "postgresql://host:bad/db"):
            with warnings.catch_warnings(record=True) as emitted:
                with self.assertRaises(ImproperlyConfigured) as error:
                    postgres_config(value)
                self.assertNotIn("private", str(error.exception))
                self.assertFalse(emitted)
