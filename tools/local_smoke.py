"""Run the existing HTTP smoke suite against isolated SQLite services and a local nginx binary.

Build frontend/web first, then run python tools/local_smoke.py PATH_TO_NGINX.
Requires Django service dependencies and requests. No Docker or seeded database needed.
"""
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
SERVICES = ("identity", "department", "grievance", "notification", "audit")


def main(binary, postgres_env=None, signing_key=None):
    dist = ROOT / "frontend/web/dist"
    if not (dist / "index.html").is_file():
        raise SystemExit("Build frontend/web first.")
    with tempfile.TemporaryDirectory(prefix="civic-smoke-") as folder:
        work = Path(folder)
        (work / "logs").mkdir()
        (work / "temp").mkdir()
        env = dict(os.environ, SECRET_KEY=secrets.token_urlsafe(48), DEBUG="True",
                   JWT_SHARED_SECRET=secrets.token_urlsafe(48), INTERNAL_SERVICE_TOKEN=secrets.token_urlsafe(48),
                   INTERNAL_CACHE_SECONDS="0", DB_ENGINE="django.db.backends.sqlite3",
                   ALLOWED_HOSTS="127.0.0.1,localhost", NO_PROXY="127.0.0.1,localhost",
                   EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
                   MEDIA_ROOT=str(work / "media"), LOG_LEVEL="ERROR", PYTHONUTF8="1")
        ports = {}
        for name in (*SERVICES, "gateway"):
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                ports[name] = sock.getsockname()[1]
            if ports[name] in [ports[k] for k in ports if k != name]:
                raise RuntimeError("Duplicate temporary port. Retry.")
            env[name.upper() + "_URL"] = f"http://127.0.0.1:{ports[name]}"

        def settings(name):
            result = dict(env, DB_NAME=str(work / (name + ".sqlite3")), SERVICE_NAME=name,
                          SERVICE_BASE_DIR=str(work / name), DJANGO_SETTINGS_MODULE="config.settings")
            if postgres_env and name != "legacy":
                for field in ("DB_HOST", "DB_PORT", "DB_USER", "DB_PASSWORD", "DB_ENGINE", "JWT_PUBLIC_KEY_FILE"):
                    result[field] = postgres_env[field]
                result.update(DB_NAME="civicsetu_" + name, JWT_PRIVATE_KEY="", JWT_PRIVATE_KEY_FILE="")
                if name == "identity":
                    result["JWT_PRIVATE_KEY_FILE"] = str(signing_key)
            return result

        def manage(name, *args, background=False):
            cmd = [sys.executable, "manage.py", *args]
            opts = dict(cwd=ROOT / "services" / name, env=settings(name))
            if background:
                children.append(subprocess.Popen(cmd, stdout=subprocess.DEVNULL, **opts))
            else:
                subprocess.run(cmd, check=True, **opts)

        def migrate(name):
            manage(name, "migrate", "--noinput", "--verbosity", "0")

        def ready(name):
            for _ in range(100):
                try:
                    with socket.create_connection(("127.0.0.1", ports[name]), timeout=0.2):
                        return
                except OSError:
                    time.sleep(0.1)
            raise RuntimeError(f"{name} failed to start")

        children = []
        try:
            with ThreadPoolExecutor(3) as pool:
                list(pool.map(migrate, SERVICES))
            # Use only synthetic rows and a new monolith database. Repeat the
            # import to exercise update paths as well as initial inserts.
            legacy = settings("legacy")
            legacy["DJANGO_SETTINGS_MODULE"] = "config.settings.dev"
            def monolith(*args):
                subprocess.run([sys.executable, "manage.py", *args], cwd=ROOT / "backend",
                               env=legacy, check=True)

            monolith("migrate", "--noinput", "--verbosity", "0")
            monolith("shell", "-c", """
from apps.accounts.models import User
from apps.complaints.services import ComplaintService
user = User.objects.create_user(email="migration@example.com", password=None, role="CITIZEN", full_name="Example Citizen")
ComplaintService.create_complaint(citizen=user, title="Migration example", description="Broken pavement near school",
                                  category="ROAD", location_address="Example Street")
""")
            export = work / "split.json"
            subprocess.run([sys.executable, "tools/split_monolith_data.py", "--sqlite", legacy["DB_NAME"],
                            "--out", str(export)], cwd=ROOT, check=True)
            migrated = json.loads(export.read_text(encoding="utf8"))["grievance"]["complaints"][0]
            def load_data(name):
                for _ in range(2):
                    manage(name, "import_monolith", str(export))
            with ThreadPoolExecutor(3) as pool:
                list(pool.map(load_data, SERVICES))
            manage("identity", "seed_demo")
            template = (ROOT / "services/gateway/default.conf.template").read_text(encoding="utf8")
            template = template.replace("listen 80;", f"listen 127.0.0.1:{ports['gateway']};")
            template = template.replace("${FRAME_ANCESTORS}", "'self'")
            template = template.replace("/usr/share/nginx/html/", f'"{dist.as_posix()}/"')
            template = template.replace("/usr/share/nginx/html;", f'"{dist.as_posix()}";')
            for name in SERVICES:
                template = template.replace(f"http://{name}:8000", env[name.upper() + "_URL"])
                manage(name, "runserver", f"127.0.0.1:{ports[name]}", "--noreload", background=True)
            for name in SERVICES:
                ready(name)
            manage("department", "seed_demo")
            for name in ("identity", "department", "grievance"):
                manage(name, "relay_outbox", background=True)

            mime = binary.parent / "conf/mime.types"
            if not mime.exists():
                mime = Path("/etc/nginx/mime.types")
            config = 'daemon off; master_process off; events {} http { include "' + mime.as_posix() + '";\n'
            (work / "nginx.conf").write_text(config + template + "\n}", encoding="utf8")
            children.append(subprocess.Popen([str(binary), "-p", work.as_posix() + "/", "-c", "nginx.conf"], cwd=work))
            ready("gateway")
            base = env["GATEWAY_URL"]
            tracked = requests.get(f"{base}/api/v1/complaints/track/{migrated['tracking_code']}/", timeout=10)
            tracked.raise_for_status()
            if tracked.json()["public_id"] != migrated["public_id"]:
                raise RuntimeError("Migration changed the public complaint id.")
            print("Verified migrated complaint after repeat import.")
            for path in ("/assets/not-found.js", "/static/missing.webp", "/missing.css"):
                if requests.get(base + path, timeout=10).status_code != 404:
                    raise RuntimeError(f"Missing asset fell back to HTML: {path}")
            for asset in dist.rglob("*"):
                if asset.is_file():
                    res = requests.get(base + "/" + asset.relative_to(dist).as_posix(), timeout=10)
                    if res.status_code != 200 or res.content != asset.read_bytes():
                        raise RuntimeError(f"Asset mismatch: {asset.name}")
            print("Verified all web assets through nginx.")
            subprocess.run([sys.executable, "tools/smoke_test_services.py", base], cwd=ROOT,
                           env=dict(settings("identity"), CIVIC_SMOKE_LOCAL="1"), check=True)
        finally:
            for child in reversed(children):
                if child.poll() is None:
                    child.terminate()
            for child in children:
                child.wait(timeout=10)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(strict=True))
