"""Render web service with Neon PostgreSQL and one trusted Vercel origin."""
from urllib.parse import urlsplit

from django.core.exceptions import ImproperlyConfigured

from .database import postgres_config
from .prod import *  # noqa: F403

host = env("RENDER_EXTERNAL_HOSTNAME", default="")
ALLOWED_HOSTS = [host] if host else ALLOWED_HOSTS
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_REDIRECT_EXEMPT = [r"^healthz$"]
FRONTEND_URL = env("FRONTEND_URL").rstrip("/")
EXTERNAL_FRONTEND = True
origin = urlsplit(FRONTEND_URL)
if (origin.scheme != "https" or not origin.hostname or origin.username is not None
        or origin.path or origin.query or origin.fragment):
    raise ImproperlyConfigured("FRONTEND_URL must be the HTTPS origin of the Vercel app.")
CORS_ALLOWED_ORIGINS = [FRONTEND_URL]
CSRF_TRUSTED_ORIGINS = [FRONTEND_URL]

DATABASES = {"default": postgres_config(env("DATABASE_URL"))}
STORAGES = {**STORAGES, "default": {"BACKEND": "apps.core.hosted_media.HostedMediaStorage"}}
LOGGING["loggers"]["apps"]["level"] = "WARNING"
EMAIL_BACKEND = env("EMAIL_BACKEND", default="django.core.mail.backends.dummy.EmailBackend")
