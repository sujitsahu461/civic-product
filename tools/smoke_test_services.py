"""End-to-end check of the running services stack, through the gateway.

    python tools/smoke_test_services.py [http://127.0.0.1:8000]

Needs the stack up (docker compose) and Identity's and Department's seed_demo run.
It signs up a new citizen, files two complaints, and creates then removes one
officer account. Officer and admin tokens come from Identity's issue_token
command, because the script does not answer the sign-in captcha. Run it from a
machine that can run `docker compose` for this project. Needs `requests`.
"""

import io
import json
import os
import struct
import subprocess
import sys
import time
import uuid
import zlib

from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
COMPOSE = ["docker", "compose", "--env-file", "services/.env"]
BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000").rstrip("/")
API = BASE + "/api/v1"
ADMIN_EMAIL = "superadmin@civicsetu.gov.in"
OFFICER_EMAIL = "officer@civicsetu.gov.in"
failures = []


def check(label, condition, detail=""):
    print(("  ok   " if condition else "  FAIL ") + label + (f"  [{detail}]" if detail and not condition else ""))
    if not condition:
        failures.append(label)


def png():
    """A valid 8x8 red PNG, built by hand so the script needs no image library."""
    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))
    rows = b"".join(b"\x00" + b"\xff\x00\x00" * 8 for _ in range(8))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 8, 8, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def staff_session(email):
    """Tokens for a demo officer or admin, from Identity's issue_token command.

    Officer and admin sign-in on the website needs the captcha, which a script
    must not answer. So this asks the Identity container directly.
    """
    command = COMPOSE + ["exec", "-T", "identity", "python", "manage.py"]
    if os.environ.get("CIVIC_SMOKE_LOCAL") == "1":
        command = [sys.executable, "services/identity/manage.py"]
    result = subprocess.run(
        command + ["issue_token", email],
        capture_output=True, text=True, cwd=ROOT,
    )
    if result.returncode != 0:
        raise SystemExit(f"issue_token failed for {email}: {result.stderr.strip()[-300:]}")
    return json.loads(result.stdout.strip().splitlines()[-1])


def register_citizen():
    """A new citizen through the public sign-up endpoint (Identity issues the tokens)."""
    email = f"smoke.citizen.{uuid.uuid4().hex[:10]}@example.com"
    response = requests.post(f"{API}/auth/register/", json={
        "email": email, "password": "Sm0ke!Test-" + uuid.uuid4().hex[:10], "full_name": "Smoke Test Citizen",
    }, timeout=15)
    if response.status_code != 201:
        raise SystemExit(f"sign-up failed: {response.status_code} {response.text[:300]}")
    return response.json()


def auth(session):
    return {"Authorization": f"Bearer {session['tokens']['access']}"}


def wait_for(fetch, predicate, seconds=15):
    deadline = time.time() + seconds
    while time.time() < deadline:
        value = fetch()
        if predicate(value):
            return value
        time.sleep(0.5)
    return fetch()


print(f"Gateway: {BASE}")
print("Gateway and routing")
check("gateway health", requests.get(f"{BASE}/healthz", timeout=10).status_code == 200)
home = requests.get(BASE + "/", timeout=10)
check("website is served", home.status_code == 200 and "<div id=\"root\"" in home.text)
check("website has the Content-Security-Policy", "default-src 'self'" in home.headers.get("Content-Security-Policy", ""))
check("deep link falls back to the app", requests.get(BASE + "/citizen/dashboard", timeout=10).status_code == 200)
check("/internal/ is not public", requests.get(BASE + "/internal/users/guest/", timeout=10).status_code == 404)
check("unknown API path is 404 JSON", requests.get(API + "/nope/", timeout=10).status_code == 404)
for name in ("identity", "department", "grievance", "notification", "audit"):
    check(f"{name} schema", requests.get(f"{BASE}/api/schema/{name}/", timeout=20).status_code == 200)

print("Sign-in (Identity)")
citizen = register_citizen()
check("citizen sign-up returns tokens", "access" in citizen["tokens"])
admin, officer = staff_session(ADMIN_EMAIL), staff_session(OFFICER_EMAIL)
captcha = requests.get(f"{API}/auth/captcha/", timeout=10)
check("captcha challenge is issued", captcha.status_code == 200 and "captcha_key" in captcha.json())
no_captcha = requests.post(f"{API}/auth/login/", json={"email": OFFICER_EMAIL, "password": "x"}, timeout=10)
check("sign-in without a captcha answer is refused", no_captcha.status_code == 400)
me = requests.get(f"{API}/auth/me/", headers=auth(citizen), timeout=10)
check("auth/me", me.status_code == 200 and me.json()["email"] == citizen["user"]["email"])
check("request without token is refused", requests.get(f"{API}/complaints/", timeout=10).status_code == 401)
refreshed = requests.post(f"{API}/auth/refresh/", json={"refresh": citizen["tokens"]["refresh"]}, timeout=10)
check("token refresh", refreshed.status_code == 200 and "access" in refreshed.json())
old_refresh = citizen["tokens"]["refresh"]
citizen["tokens"].update(refreshed.json())
check("refresh token rotates", old_refresh != citizen["tokens"]["refresh"])
replay = requests.post(f"{API}/auth/refresh/", json={"refresh": old_refresh}, timeout=10)
check("old refresh token is refused", replay.status_code == 400)

print("Department and routing")
departments = requests.get(f"{API}/departments/", headers=auth(citizen), timeout=10).json()["results"]
by_name = {d["name"]: d for d in departments}
check("departments list", {"Road", "Water"} <= set(by_name))
officer_id = officer["user"]["public_id"]
road_officers = requests.get(f"{API}/departments/{by_name['Road']['public_id']}/authorities/",
                             headers=auth(admin), timeout=10).json()["results"]
check("demo officer is in Road, with name from Identity",
      any(a["user"]["public_id"] == officer_id and a["user"]["email"] == OFFICER_EMAIL for a in road_officers))
profile = requests.get(f"{API}/users/profile/authority/", headers=auth(officer), timeout=10).json()
check("officer profile shows the department (Identity asks Department)",
      any(d["department_name"] == "Road" for d in profile.get("departments", [])))

print("Complaint as a guest, with a photo (Grievance)")
title = f"Smoke test pothole {uuid.uuid4().hex[:8]}"
created = requests.post(f"{API}/complaints/create/", data={
    "title": title, "description": "Deep pothole on the main road near the market, vehicles are getting damaged.",
    "category": "ROAD", "priority": "HIGH", "location_address": "Main Road, Ward 4",
    "latitude": "21.4669", "longitude": "83.9812",
}, files={"images": ("pothole.png", io.BytesIO(png()), "image/png")}, timeout=30)
check("guest can file a complaint", created.status_code == 201, created.text[:200])
complaint = created.json()
code, complaint_id = complaint["tracking_code"], complaint["public_id"]
tracked = requests.get(f"{API}/complaints/track/{code}/", timeout=10)
check("track by code without signing in", tracked.status_code == 200 and tracked.json()["status"] == "PENDING")

print("Officer queue and scoping")
queue = requests.get(f"{API}/authority/complaints/", headers=auth(officer), params={"q": title}, timeout=10).json()
check("Road officer sees the ROAD complaint", any(c["public_id"] == complaint_id for c in queue["results"]))
detail = requests.get(f"{API}/authority/complaints/{complaint_id}/", headers=auth(officer), timeout=10)
check("officer opens it, photo attached", detail.status_code == 200 and len(detail.json().get("images", [])) == 1)
if detail.status_code == 200 and detail.json().get("images"):
    image_url = detail.json()["images"][0]["image"]
    image_url = image_url if image_url.startswith("http") else BASE + image_url
    check("photo is served through the gateway", requests.get(image_url, timeout=10).status_code == 200)
check("citizen cannot open someone else's complaint",
      requests.get(f"{API}/complaints/{complaint_id}/", headers=auth(citizen), timeout=10).status_code in (403, 404))
note = requests.get(f"{API}/authority/notifications/", headers=auth(officer), timeout=10)
new_alert = wait_for(
    lambda: requests.get(f"{API}/authority/notifications/", headers=auth(officer), timeout=10).json()["results"],
    lambda rows: any(r["complaint_tracking_code"] == code for r in rows))
check("officer is notified of the new complaint (outbox -> Notification)",
      note.status_code == 200 and any(r["complaint_tracking_code"] == code for r in new_alert))

print("A complaint the citizen owns: status, notes, notification, rating")
mine = requests.post(f"{API}/complaints/create/", headers=auth(citizen), data={
    "title": f"Smoke test road crack {uuid.uuid4().hex[:8]}",
    "description": "Long crack across the road surface outside the school gate.",
    "category": "ROAD", "location_address": "School Road",
}, timeout=30).json()
status_url = f"{API}/authority/complaints/{mine['public_id']}/status/"
refused = requests.patch(status_url, headers=auth(officer), json={"status": "RESOLVED"}, timeout=10)
check("resolving without a note is refused", refused.status_code == 400)
moved = requests.patch(status_url, headers=auth(officer), json={"status": "IN_PROGRESS"}, timeout=10)
check("officer moves it to IN_PROGRESS", moved.status_code == 200, moved.text[:200])
resolved = requests.patch(status_url, headers=auth(officer),
                          json={"status": "RESOLVED", "remarks": "Crack sealed and resurfaced."}, timeout=10)
check("officer resolves it with a note", resolved.status_code == 200, resolved.text[:200])
inbox = wait_for(
    lambda: requests.get(f"{API}/notifications/", headers=auth(citizen), timeout=10).json()["notifications"],
    lambda rows: sum(r["complaint_tracking_code"] == mine["tracking_code"] for r in rows) >= 2)
check("citizen gets the status notifications",
      sum(r["complaint_tracking_code"] == mine["tracking_code"] for r in inbox) >= 2)
rating = requests.post(f"{API}/feedback/submit/", headers=auth(citizen), json={
    "complaint_public_id": mine["public_id"], "rating": 5, "comments": "Fixed quickly.",
}, timeout=10)
check("citizen rates the resolved complaint", rating.status_code == 201, rating.text[:200])
timeline = requests.get(f"{API}/complaints/{mine['public_id']}/timeline/", timeout=10)
check("public timeline", timeline.status_code == 200 and len(timeline.json()) >= 3)
check("public timeline omits feedback text", "Fixed quickly." not in timeline.text)
public = requests.get(f"{API}/complaints/track/{mine['tracking_code']}/", timeout=10)
check("public tracking omits private feedback", public.status_code == 200
      and public.json()["feedback"]["comments"] == "" and not public.json()["location_address"])

print("Audit trail (outbox -> Audit)")
check("audit log is super-admin only",
      requests.get(f"{API}/audit-logs/", headers=auth(officer), timeout=10).status_code == 403)
entries = wait_for(
    lambda: requests.get(f"{API}/audit-logs/", headers=auth(admin), params={"search": mine["tracking_code"]},
                         timeout=10).json()["results"],
    lambda rows: {"COMPLAINT_CREATED", "COMPLAINT_STATUS_UPDATE"} <= {r["action"] for r in rows})
actions = {r["action"] for r in entries}
check("complaint creation and status changes are audited", {"COMPLAINT_CREATED", "COMPLAINT_STATUS_UPDATE"} <= actions,
      str(actions))
signups = wait_for(
    lambda: requests.get(f"{API}/audit-logs/", headers=auth(admin),
                         params={"action": "AUTH_REGISTER", "actor_email": citizen["user"]["email"]}, timeout=10).json(),
    lambda page: page["count"] >= 1)
check("the sign-up is audited (Identity outbox -> Audit)", signups["count"] >= 1)

print("Super admin: users and departments across services")
new_email = f"smoke.officer.{uuid.uuid4().hex[:8]}@example.com"
new_officer = requests.post(f"{API}/users/create/", headers=auth(admin), json={
    "email": new_email, "password": "Sm0ke!Test-" + uuid.uuid4().hex[:8], "full_name": "Smoke Test Officer",
    "role": "AUTHORITY",
}, timeout=10)
check("admin creates an officer account", new_officer.status_code == 201, new_officer.text[:200])
if new_officer.status_code == 201:
    new_id = new_officer.json()["public_id"]
    assign = requests.post(f"{API}/departments/{by_name['Water']['public_id']}/authorities/assign/",
                           headers=auth(admin), json={"user_public_id": new_id, "designation": "Inspector"}, timeout=10)
    check("admin assigns them to Water (Department checks the user with Identity)", assign.status_code == 201,
          assign.text[:200])
    bogus = requests.post(f"{API}/departments/{by_name['Water']['public_id']}/authorities/assign/",
                          headers=auth(admin), json={"user_public_id": str(uuid.uuid4())}, timeout=10)
    check("assigning an unknown user is refused", bogus.status_code == 400)
    search = requests.get(f"{API}/users/search/", headers=auth(admin), params={"q": new_email}, timeout=10).json()
    rows = search.get("results", search)
    check("user search shows the department", any(
        r["email"] == new_email and any(d["department_name"] == "Water" for d in r["departments"]) for r in rows))
    removed = requests.delete(f"{API}/departments/{by_name['Water']['public_id']}/authorities/{new_id}/",
                              headers=auth(admin), timeout=10)
    check("admin removes the assignment", removed.status_code == 200)
    requests.delete(f"{API}/users/{new_id}/", headers=auth(admin), timeout=10)
check("citizen cannot create users",
      requests.post(f"{API}/users/create/", headers=auth(citizen), json={}, timeout=10).status_code == 403)
stats = requests.get(f"{API}/authority/analytics/stats/", headers=auth(admin), timeout=10)
check("analytics", stats.status_code == 200)

print("Sign-out")
out = requests.post(f"{API}/auth/logout/", headers=auth(citizen), json={"refresh": citizen["tokens"]["refresh"]}, timeout=10)
check("sign-out", out.status_code == 205)
again = requests.post(f"{API}/auth/refresh/", json={"refresh": citizen["tokens"]["refresh"]}, timeout=10)
check("a signed-out refresh token is refused", again.status_code == 400)

print()
if failures:
    print(f"{len(failures)} check(s) FAILED:")
    for label in failures:
        print("  - " + label)
    sys.exit(1)
print("All checks passed.")
