"""Settings shared by every CivicSetu service.

A service's own settings module does::

    from civic_common.base_settings import *  # noqa: F403
    SERVICE_NAME = "grievance"
    INSTALLED_APPS += ["apps.complaints", ...]

Values come from environment variables (or a ``.env`` file next to manage.py).
"""

import sys
from datetime import timedelta
from pathlib import Path

import environ

env = environ.Env(
    DEBUG=(bool, False),
    ALLOWED_HOSTS=(list, ["*"]),
    CSRF_TRUSTED_ORIGINS=(list, []),
    CORS_ALLOWED_ORIGINS=(list, []),
)

# The service directory: the folder that holds manage.py.
BASE_DIR = Path(env.str("SERVICE_BASE_DIR", default=str(Path.cwd())))
if (BASE_DIR / ".env").exists():
    environ.Env.read_env(BASE_DIR / ".env")

TESTING = "test" in sys.argv[1:2]

SERVICE_NAME = env("SERVICE_NAME", default="service")
SECRET_KEY = env("SECRET_KEY", default="test-only-secret-key-not-for-production-use" if TESTING else environ.Env.NOTSET)
DEBUG = env("DEBUG")
# Services sit behind the gateway and are not reachable from outside, so any host is accepted.
ALLOWED_HOSTS = env("ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = env("CSRF_TRUSTED_ORIGINS")
USE_X_FORWARDED_HOST = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.staticfiles",
    "corsheaders",
    "rest_framework",
    "drf_spectacular",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.middleware.common.CommonMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
            ],
        },
    },
]

# --- Database: one database per service -------------------------------------
DB_ENGINE = env("DB_ENGINE", default="django.db.backends.postgresql")
if TESTING and not env.bool("TEST_ON_POSTGRES", default=False):
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
elif "sqlite" in DB_ENGINE:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / env("DB_NAME", default="db.sqlite3"),
        }
    }
else:
    _db_options = {}
    if env("DB_SSLMODE", default=""):
        _db_options["sslmode"] = env("DB_SSLMODE")
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": env("DB_NAME", default=f"civicsetu_{SERVICE_NAME}"),
            "USER": env("DB_USER", default="postgres"),
            "PASSWORD": env("DB_PASSWORD", default=""),
            "HOST": env("DB_HOST", default="127.0.0.1"),
            "PORT": env.int("DB_PORT", default=5432),
            "CONN_MAX_AGE": env.int("DB_CONN_MAX_AGE", default=0),
            "CONN_HEALTH_CHECKS": True,
            "OPTIONS": _db_options,
        }
    }

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

STATIC_URL = env("STATIC_URL", default="/static/")
STATIC_ROOT = BASE_DIR / env("STATIC_ROOT", default="staticfiles")
MEDIA_URL = env("MEDIA_URL", default="/media/")
MEDIA_ROOT = BASE_DIR / env("MEDIA_ROOT", default="media")
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}

CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}

# --- Tokens ------------------------------------------------------------------
# Identity signs with the private key; every service verifies with the public key.
# Without keys (tests, quick local runs) all services fall back to one shared secret.


def _read_key(name):
    path = env.str(f"{name}_FILE", default="")
    if path and Path(path).exists():
        return Path(path).read_text()
    return env.str(name, default="").replace("\\n", "\n")


JWT_PUBLIC_KEY = _read_key("JWT_PUBLIC_KEY")
JWT_PRIVATE_KEY = _read_key("JWT_PRIVATE_KEY")

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=env.int("JWT_ACCESS_TOKEN_MINUTES", default=15)),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=env.int("JWT_REFRESH_TOKEN_DAYS", default=7)),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "UPDATE_LAST_LOGIN": True,
    "AUTH_HEADER_TYPES": ("Bearer",),
    # The token names the user by public UUID, never by a database id.
    "USER_ID_FIELD": "public_id",
    "USER_ID_CLAIM": "user_id",
}
if JWT_PUBLIC_KEY:
    SIMPLE_JWT.update({"ALGORITHM": "RS256", "VERIFYING_KEY": JWT_PUBLIC_KEY, "SIGNING_KEY": JWT_PRIVATE_KEY or None})
else:
    SIMPLE_JWT.update({"ALGORITHM": "HS256", "SIGNING_KEY": env("JWT_SHARED_SECRET", default=SECRET_KEY)})

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ("civic_common.auth.ServiceJWTAuthentication",),
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
    "DEFAULT_RENDERER_CLASSES": ("rest_framework.renderers.JSONRenderer",),
    "DEFAULT_PARSER_CLASSES": (
        "rest_framework.parsers.JSONParser",
        "rest_framework.parsers.MultiPartParser",
        "rest_framework.parsers.FormParser",
    ),
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "PAGE_SIZE": 20,
    "EXCEPTION_HANDLER": "civic_common.exceptions.exception_handler",
    "UNAUTHENTICATED_USER": "django.contrib.auth.models.AnonymousUser",
    "DEFAULT_THROTTLE_CLASSES": (
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
        "rest_framework.throttling.ScopedRateThrottle",
    ),
    "DEFAULT_THROTTLE_RATES": {"anon": "1000/hour", "user": "5000/hour", "auth": "120/minute"},
}
if DEBUG or TESTING or env.bool("DISABLE_THROTTLING", default=False):
    REST_FRAMEWORK["DEFAULT_THROTTLE_CLASSES"] = ()
    REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"] = {"anon": None, "user": None, "auth": None}

SPECTACULAR_SETTINGS = {
    "TITLE": f"CivicSetu {SERVICE_NAME} service",
    "DESCRIPTION": "Part of the CivicSetu civic engagement platform.",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "COMPONENT_SPLIT_REQUEST": True,
    "ENUM_NAME_OVERRIDES": {"UserRoleEnum": "civic_common.enums.UserRole"},
}

CORS_ALLOWED_ORIGINS = env("CORS_ALLOWED_ORIGINS")
CORS_ALLOW_ALL_ORIGINS = env.bool("CORS_ALLOW_ALL_ORIGINS", default=DEBUG)
CORS_ALLOW_CREDENTIALS = True

# --- Calls between services ---------------------------------------------------
INTERNAL_SERVICE_TOKEN = env("INTERNAL_SERVICE_TOKEN", default="test-internal-token" if TESTING else "")
INTERNAL_HTTP_TIMEOUT = env.float("INTERNAL_HTTP_TIMEOUT", default=5.0)
INTERNAL_CACHE_SECONDS = 0 if TESTING else env.int("INTERNAL_CACHE_SECONDS", default=30)
IDENTITY_URL = env("IDENTITY_URL", default="http://127.0.0.1:8001")
DEPARTMENT_URL = env("DEPARTMENT_URL", default="http://127.0.0.1:8002")
GRIEVANCE_URL = env("GRIEVANCE_URL", default="http://127.0.0.1:8003")
NOTIFICATION_URL = env("NOTIFICATION_URL", default="http://127.0.0.1:8004")
AUDIT_URL = env("AUDIT_URL", default="http://127.0.0.1:8005")

# Where the outbox relay delivers each kind of event.
OUTBOX_DESTINATIONS = {
    "audit": f"{AUDIT_URL.rstrip('/')}/internal/audit/",
    "notification": f"{NOTIFICATION_URL.rstrip('/')}/internal/notifications/",
}

# --- Logging: to stdout, so the container platform collects it ---------------
LOG_LEVEL = env("LOG_LEVEL", default="INFO")
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "simple": {"format": f"{{levelname}} {{asctime}} {SERVICE_NAME} {{name}} {{message}}", "style": "{"},
    },
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "simple"}},
    "root": {"handlers": ["console"], "level": LOG_LEVEL},
    "loggers": {
        "django": {"handlers": ["console"], "level": "CRITICAL" if TESTING else LOG_LEVEL, "propagate": False},
        "apps": {"handlers": ["console"], "level": "CRITICAL" if TESTING else LOG_LEVEL, "propagate": False},
        "civic_common": {"handlers": ["console"], "level": "CRITICAL" if TESTING else LOG_LEVEL, "propagate": False},
    },
}

if TESTING:
    PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
    EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
