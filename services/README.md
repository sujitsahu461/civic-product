# CivicSetu services

The CivicSetu backend as five services behind one gateway. The public API (`/api/v1/...`) is the same as the monolith's, so the website (`frontend/web`) and the mobile app (`frontend/mobile`) work without changes.

`backend/` (the monolith) is still in the repository as the reference and fallback. The two do not share a database.

## The services

| Service | Owns | Public paths |
| :--- | :--- | :--- |
| `identity` | Users, sign-in, tokens, captcha, password reset, profile images, Django admin | `/api/v1/auth/`, `/api/v1/users/`, `/admin/` |
| `department` | Departments, officer assignments, the routing rule (which department handles which category) | `/api/v1/departments/` |
| `grievance` | Complaints, evidence files, timeline, ratings, officer workspace and analytics | `/api/v1/complaints/`, `/api/v1/feedback/`, `/api/v1/authority/` |
| `notification` | In-app notifications | `/api/v1/notifications/`, `/api/v1/authority/notifications/` |
| `audit` | The audit trail | `/api/v1/audit-logs/` |
| `gateway` | nginx: routes each path to its service, serves the website bundle, sets security headers | everything on port 8000 |

`common/civic_common` is a shared Python library (token checking, permissions, service-to-service clients, the outbox, base settings, test helpers). It is installed into every service image.

```
 website / mobile app
        │
        ▼
     gateway (nginx, :8000) ──► identity ──► civicsetu_identity
        │                  ├──► department ──► civicsetu_department
        │                  ├──► grievance ──► civicsetu_grievance
        │                  ├──► notification ──► civicsetu_notification
        │                  └──► audit ──► civicsetu_audit
        │
   one PostgreSQL server, one database per service; no table is shared
```

## How they work together

**Tokens.** Identity signs JWTs with an RSA private key (RS256). The token names the user by public UUID and carries role, status, email and name. Every other service checks the signature with the public key and takes the user from the token; none of them can issue a token. On refresh, Identity re-reads the user, so a changed role is picked up and a suspended account is refused. A suspended user's current access token keeps working on the other services until it expires (15 minutes at most).

**Calls between services** (`civic_common/clients.py`) use `/internal/...` endpoints, which need the shared `INTERNAL_SERVICE_TOKEN` header. The gateway returns 404 for `/internal/` and strips that header from outside requests.

| Caller | Asks | For |
| :--- | :--- | :--- |
| grievance | department | categories an officer covers; officers for a category |
| grievance, department | identity | user details by UUID; super admins; the guest account |
| identity | department | an officer's departments, for profile responses |

Answers are cached for 30 seconds (`INTERNAL_CACHE_SECONDS`), so a new department assignment can take up to 30 seconds to change what an officer sees. If a needed service is down the caller answers `503` with a plain message.

**Audit entries and notifications** go through an outbox. The service that causes one writes an `outbox_events` row in the same database transaction as the change; a relay process (`manage.py relay_outbox`, one container per producing service) posts it to the Audit or Notification service and retries until it succeeds. The receivers ignore an event they have already stored. So entries arrive about a second after the action, and none is lost while a service is down. The relay is the piece to replace with Azure Service Bus later.

**User data outside Identity.**
- `department`, `notification` and `audit` store only user UUIDs.
- `grievance` keeps a small local copy of each user it deals with (`user_refs`: name, email, role, status; no password), keyed by UUID. It is refreshed from the token on each request and from Identity when another user is referenced. This lets complaint lists show and filter by citizen or officer without calling Identity for every row, and keeps complaints readable when Identity is down.

## Run it

Needs Docker. From the repository root:

```bash
python tools/setup_services.py                           # once: writes services/.env and the token key pair
docker compose --env-file services/.env up --build       # http://127.0.0.1:8000
```

Demo data for a fresh install (in this order):

```bash
docker compose --env-file services/.env exec identity python manage.py seed_demo
docker compose --env-file services/.env exec department python manage.py seed_demo
docker compose --env-file services/.env exec grievance python manage.py seed_demo
```

The demo accounts and their passwords are listed in `identity/apps/accounts/management/commands/seed_demo.py`. Do not run `seed_demo` on a real deployment. For a real first admin use `docker compose ... exec identity python manage.py createsuperuser`.

API docs are per service: `http://127.0.0.1:8000/api/docs/` links to each.

The mobile app and the Vite dev server already point at port 8000, so `npm run web` in `frontend/mobile` and `npm run dev` in `frontend/web` work against the gateway as they did against the monolith.

## Bring over the monolith's data

```bash
python tools/split_monolith_data.py --sqlite backend/db.sqlite3 --out split.json
```

The script only reads the old database. Then, for each of `identity department grievance notification audit`:

```bash
docker compose --env-file services/.env cp split.json identity:/tmp/split.json
docker compose --env-file services/.env exec identity python manage.py import_monolith /tmp/split.json
```

Imports can be repeated safely. Password hashes are kept, so existing passwords work. Uploaded files are not in the export: copy `backend/media/profile_images` into the `identity-media` volume and the rest of `backend/media` into `grievance-media`. `split.json` contains password hashes; delete it afterwards.

## Tests

Each service has its own tests and runs them without the other services (they are replaced by stand-ins from `civic_common/testing.py`), on in-memory SQLite:

```bash
python -m venv services/.venv
services/.venv/Scripts/python -m pip install -e services/common "Pillow>=10.4.0"     # Linux/macOS: services/.venv/bin/python
cd services/grievance && ../.venv/Scripts/python manage.py test                        # same for the other four
```

`tools/smoke_test_services.py` exercises the running stack through the gateway.

## Run one service without Docker

Copy the service's `.env.example` to `.env`, then `python manage.py migrate` and `python manage.py runserver 8003` (ports 8001–8005 are the defaults the services expect of each other). Without key files all services sign and verify tokens with `JWT_SHARED_SECRET`, which must then be the same in every `.env`.

## What changed for users

- Everyone signs in again once (old tokens are not valid).
- Notifications and audit entries appear about a second after the action.
- Swagger is one page per service.
- The Django admin site covers Identity data (users) only.

## Not done yet

- No Azure deployment, CI pipeline or infrastructure code.
- Evidence files and profile images are on Docker volumes, so `grievance` and `identity` can each run only one copy until files move to object storage.
- Rate limits are counted per service process, not shared.
- The other four services in the README's target (Triage, Media, Feedback, Reporting) are still inside `grievance`.
