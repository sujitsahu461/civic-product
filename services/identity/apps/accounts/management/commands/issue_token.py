"""Print a token pair for an existing user, for local testing and the smoke test.

    python manage.py issue_token officer@civicsetu.gov.in

Whoever can run this already has shell access to the Identity service and its
signing key. It is a testing aid, not a sign-in path: it skips the password and
the captcha, so it is audited as a system event.
"""

import json

from django.core.management.base import BaseCommand, CommandError

from apps.accounts.models import User, UserStatus
from apps.accounts.services import TokenService
from civic_common.enums import AuditAction
from civic_common.outbox.services import AuditLogService


class Command(BaseCommand):
    help = "Print access and refresh tokens for a user (testing aid)."

    def add_arguments(self, parser):
        parser.add_argument("email")

    def handle(self, *args, **options):
        user = User.objects.filter(email__iexact=options["email"]).first()
        if user is None:
            raise CommandError("No such user.")
        if not user.is_active or user.status != UserStatus.ACTIVE:
            raise CommandError("That account is not active.")
        tokens = TokenService.issue_tokens(user)
        AuditLogService.safe_log(
            AuditAction.SYSTEM_EVENT, "User", user.public_id,
            metadata={"event": "token_issued_from_command_line", "email": user.email},
        )
        self.stdout.write(json.dumps({
            "user": {"public_id": str(user.public_id), "email": user.email, "role": user.role},
            "tokens": tokens,
        }))
