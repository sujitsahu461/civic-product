"""Parse a Render database secret without logging its contents."""
import re
from urllib.parse import urlsplit

import environ
from django.core.exceptions import ImproperlyConfigured


def postgres_config(value):
    # Neon offers a URI, a dotenv assignment and a psql command. Only parse text.
    raw = value.strip()
    raw = re.sub(r"^(?:(?:export\s+)?[A-Za-z_]\w*\s*=\s*|psql\s+)", "", raw, count=1)
    if len(raw) >= 2 and raw[0] in ("'", '"') and raw[-1] == raw[0]:
        raw = raw[1:-1].strip()
    error = "Set DATABASE_URL to the complete PostgreSQL connection URI from Neon."
    try:
        parsed = urlsplit(raw)
        if (
            parsed.scheme not in {"postgres", "postgresql"}
            or not parsed.hostname or not parsed.path.strip("/")
            or parsed.fragment or re.search(r"""[\s'"]""", raw)
        ):
            raise ImproperlyConfigured(error)
        db = environ.Env.db_url_config(raw)
    except (ValueError, TypeError, KeyError):
        raise ImproperlyConfigured(error) from None
    if db.get("ENGINE") != "django.db.backends.postgresql" or not db.get("HOST"):
        raise ImproperlyConfigured(error)
    options = db.setdefault("OPTIONS", {})
    if options.get("sslmode") not in ("require", "verify-ca", "verify-full"):
        options["sslmode"] = "require"
    options.setdefault("connect_timeout", 10)
    db.update(CONN_MAX_AGE=0, DISABLE_SERVER_SIDE_CURSORS=True)
    return db
