import time

from django.core.management.base import BaseCommand
from django.db import close_old_connections

from civic_common.outbox.services import deliver_pending


class Command(BaseCommand):
    help = "Deliver outbox events (audit entries, notifications) to the services that store them."

    def add_arguments(self, parser):
        parser.add_argument("--interval", type=float, default=1.0, help="Seconds to wait when the outbox is empty.")
        parser.add_argument("--once", action="store_true", help="Deliver what is pending, then exit.")

    def handle(self, *args, **options):
        self.stdout.write("Outbox relay started.")
        while True:
            close_old_connections()
            try:
                delivered = deliver_pending()
            except Exception as exc:  # noqa: BLE001 - keep the relay alive
                self.stderr.write(f"Outbox relay error: {exc}")
                delivered = 0
            if options["once"]:
                self.stdout.write(f"Delivered {delivered} event(s).")
                return
            if not delivered:
                time.sleep(options["interval"])
