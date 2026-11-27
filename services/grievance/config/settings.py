from civic_common.base_settings import *  # noqa: F403
from civic_common.base_settings import BASE_DIR, INSTALLED_APPS, REST_FRAMEWORK, env

INSTALLED_APPS += [
    "civic_common.outbox",
    "apps.userrefs",
    "apps.complaints",
    "apps.complaint_images",
    "apps.complaint_history",
    "apps.feedback",
    "apps.authority",
]

# A local copy of user facts (no passwords, no sign-in); see apps/userrefs/models.py.
AUTH_USER_MODEL = "userrefs.UserRef"

REST_FRAMEWORK = {
    **REST_FRAMEWORK,
    "DEFAULT_AUTHENTICATION_CLASSES": ("apps.userrefs.auth.LocalUserJWTAuthentication",),
}

# Evidence files (photos, voice notes, videos) are stored by this service.
MEDIA_ROOT = BASE_DIR / env("MEDIA_ROOT", default="media")
TEST_RUNNER = "apps.testing.GrievanceTestRunner"
