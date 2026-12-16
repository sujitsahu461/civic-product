"""Copy the monolith's data into a file the five services can import.

The monolith kept everything in one database and linked rows by integer ids.
The services each have their own database and refer to users and complaints
by public UUID. This script only READS the old database and writes one JSON
file, with every cross-service link already turned into a UUID.

    # SQLite
    python tools/split_monolith_data.py --sqlite backend/db.sqlite3 --out split.json
    # PostgreSQL (needs psycopg2; the password is read from PGPASSWORD)
    python tools/split_monolith_data.py --postgres "host=127.0.0.1 dbname=civicsetu_db user=postgres" --out split.json

Then load it, one service at a time (each import is safe to repeat):

    docker compose --env-file services/.env cp split.json identity:/tmp/split.json
    docker compose --env-file services/.env exec identity python manage.py import_monolith /tmp/split.json
    ... and the same for department, grievance, notification, audit.

Uploaded files are not in the database: copy backend/media/profile_images into
the identity-media volume and the rest of backend/media into grievance-media.
The JSON holds password hashes and personal data: keep it out of git and delete
it after the import.
"""

import argparse
import json
import re
import sqlite3
import sys
from datetime import date, datetime, timezone
from decimal import Decimal

TABLES = [
    "users", "departments", "department_authorities", "complaints", "complaint_images",
    "complaint_attachments", "complaint_history", "feedback", "notifications", "audit_logs",
]


def read_tables(connection, placeholder_style):
    data = {}
    cursor = connection.cursor()
    for table in TABLES:
        cursor.execute(f"SELECT * FROM {table} ORDER BY id")  # noqa: S608 - fixed table names
        columns = [c[0] for c in cursor.description]
        data[table] = [dict(zip(columns, row)) for row in cursor.fetchall()]
    return data


def as_uuid(value):
    """SQLite stores UUIDs as 32 hex characters; PostgreSQL returns uuid objects."""
    if value is None:
        return None
    text = str(value).replace("-", "")
    return f"{text[:8]}-{text[8:12]}-{text[12:16]}-{text[16:20]}-{text[20:]}"


def as_json(value):
    if isinstance(value, (dict, list)):
        return value
    if value in (None, ""):
        return {}
    return json.loads(value)


_NAIVE_TIMESTAMP = re.compile(r"^\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(\.\d+)?$")


def clean(value):
    if isinstance(value, datetime):
        # Django stores times in UTC; say so explicitly when the driver did not.
        return (value if value.tzinfo else value.replace(tzinfo=timezone.utc)).isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, str) and _NAIVE_TIMESTAMP.match(value):
        # SQLite returns timestamps as text without a zone. They are UTC.
        return value.replace(" ", "T") + "+00:00"
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, memoryview):
        return bytes(value).decode()
    return value


def pick(row, *names):
    return {name: clean(row[name]) for name in names}


def build(data):
    user_uuid = {u["id"]: as_uuid(u["public_id"]) for u in data["users"]}
    complaint = {c["id"]: c for c in data["complaints"]}
    complaint_uuid = {cid: as_uuid(c["public_id"]) for cid, c in complaint.items()}
    department_uuid = {d["id"]: as_uuid(d["public_id"]) for d in data["departments"]}

    def user(value):
        return user_uuid.get(value)

    identity = [
        {
            **pick(u, "email", "username", "password", "full_name", "phone", "role", "status", "bio", "address",
                   "department", "designation", "profile_image", "last_login", "date_joined", "created_at",
                   "updated_at", "first_name", "last_name"),
            "public_id": user_uuid[u["id"]],
            "is_active": bool(u["is_active"]), "is_staff": bool(u["is_staff"]), "is_superuser": bool(u["is_superuser"]),
        }
        for u in data["users"]
    ]

    # Grievance keeps a small local copy of each user it refers to (no passwords).
    referenced = set()
    for c in data["complaints"]:
        referenced.update({c["citizen_id"], c["assigned_authority_id"]})
    for table, column in (("complaint_attachments", "uploader_id"), ("complaint_history", "actor_id"),
                          ("feedback", "citizen_id")):
        referenced.update(r[column] for r in data[table])
    user_refs = [
        {
            **pick(u, "email", "full_name", "role", "status"), "public_id": user_uuid[u["id"]],
            "phone": u["phone"] or "", "is_active": bool(u["is_active"]),
            "is_staff": bool(u["is_staff"]), "is_superuser": bool(u["is_superuser"]),
        }
        for u in data["users"] if u["id"] in referenced
    ]

    return {
        "identity": {"users": identity},
        "department": {
            "departments": [
                {**pick(d, "name", "slug", "description", "contact_email", "contact_phone", "status",
                        "created_at", "updated_at"), "public_id": department_uuid[d["id"]]}
                for d in data["departments"]
            ],
            "authorities": [
                {**pick(a, "designation", "assigned_at"), "is_head": bool(a["is_head"]),
                 "department": department_uuid[a["department_id"]], "user_id": user(a["user_id"])}
                for a in data["department_authorities"]
            ],
        },
        "grievance": {
            "users": user_refs,
            "complaints": [
                {**pick(c, "tracking_code", "title", "description", "status", "priority", "category",
                        "location_address", "latitude", "longitude", "resolution_notes", "created_at",
                        "updated_at", "resolved_at"),
                 "public_id": complaint_uuid[c["id"]], "citizen": user(c["citizen_id"]),
                 "assigned_authority": user(c["assigned_authority_id"])}
                for c in data["complaints"]
            ],
            "images": [
                {**pick(i, "image", "caption", "uploaded_at"), "public_id": as_uuid(i["public_id"]),
                 "complaint": complaint_uuid[i["complaint_id"]]}
                for i in data["complaint_images"]
            ],
            "attachments": [
                {**pick(a, "file", "attachment_type", "original_filename", "content_type", "file_size", "caption",
                        "duration_seconds", "uploaded_at"),
                 "public_id": as_uuid(a["public_id"]), "complaint": complaint_uuid[a["complaint_id"]],
                 "uploader": user(a["uploader_id"])}
                for a in data["complaint_attachments"]
            ],
            "history": [
                {**pick(h, "action", "old_status", "new_status", "remarks", "created_at"),
                 "public_id": as_uuid(h["public_id"]), "complaint": complaint_uuid[h["complaint_id"]],
                 "actor": user(h["actor_id"])}
                for h in data["complaint_history"]
            ],
            "feedback": [
                {**pick(f, "rating", "satisfaction_level", "resolution_quality", "timeliness", "comments",
                        "created_at", "updated_at"),
                 "is_issue_resolved": bool(f["is_issue_resolved"]), "public_id": as_uuid(f["public_id"]),
                 "complaint": complaint_uuid[f["complaint_id"]], "citizen": user(f["citizen_id"])}
                for f in data["feedback"]
            ],
        },
        "notification": {
            "notifications": [
                {**pick(n, "title", "message", "notification_type", "created_at"),
                 "is_read": bool(n["is_read"]), "public_id": as_uuid(n["public_id"]),
                 "recipient_id": user(n["recipient_id"]),
                 "complaint_id": complaint_uuid.get(n["complaint_id"]),
                 "complaint_tracking_code": complaint.get(n["complaint_id"], {}).get("tracking_code", ""),
                 "complaint_title": complaint.get(n["complaint_id"], {}).get("title", "")}
                for n in data["notifications"]
            ],
        },
        "audit": {
            "logs": [
                {**pick(a, "actor_email", "actor_role", "action", "entity_type", "entity_id", "ip_address",
                        "user_agent", "created_at"),
                 "public_id": as_uuid(a["public_id"]), "actor_id": user(a["actor_id"]),
                 "metadata": as_json(a["metadata"])}
                for a in data["audit_logs"]
            ],
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--sqlite", help="path to the monolith's SQLite file")
    source.add_argument("--postgres", help="libpq connection string for the monolith's PostgreSQL database")
    parser.add_argument("--out", required=True, help="JSON file to write")
    args = parser.parse_args()

    if args.sqlite:
        connection = sqlite3.connect(f"file:{args.sqlite}?mode=ro", uri=True)  # read-only
        data = read_tables(connection, "?")
    else:
        try:
            import psycopg2
        except ImportError:
            sys.exit("psycopg2 is needed for --postgres")
        connection = psycopg2.connect(args.postgres)
        connection.set_session(readonly=True)
        data = read_tables(connection, "%s")
    connection.close()

    result = build(data)
    import os

    # Create once, with owner-only permissions where supported.
    descriptor = os.open(args.out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=1, ensure_ascii=False)
    for service, sections in result.items():
        print(service + ": " + ", ".join(f"{len(rows)} {name}" for name, rows in sections.items()))
    print(f"Written to {args.out}. It contains password hashes: do not commit it.")


if __name__ == "__main__":
    main()
