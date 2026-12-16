"""Render web service with Neon PostgreSQL and one trusted Vercel origin."""
from urllib.parse import urlsplit

from django.core.exceptions import ImproperlyConfigured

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

db = env.db("DATABASE_URL")
if db["ENGINE"] != "django.db.backends.postgresql" or not db.get("HOST"):
    raise ImproperlyConfigured("DATABASE_URL must point to PostgreSQL.")
options = db.setdefault("OPTIONS", {})
if options.get("sslmode") not in ("require", "verify-ca", "verify-full"):
    options["sslmode"] = "require"
options.setdefault("connect_timeout", 10)
db.update(CONN_MAX_AGE=0, DISABLE_SERVER_SIDE_CURSORS=True)
DATABASES = {"default": db}
STORAGES = {**STORAGES, "default": {"BACKEND": "apps.core.hosted_media.HostedMediaStorage"}}
LOGGING["loggers"]["apps"]["level"] = "WARNING"
EMAIL_BACKEND = env("EMAIL_BACKEND", default="django.core.mail.backends.dummy.EmailBackend")
