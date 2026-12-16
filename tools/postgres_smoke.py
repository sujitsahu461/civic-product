"""Launch a temporary PostgreSQL cluster, run database tests and exercise the gateway.

Usage: python tools/postgres_smoke.py PATH_TO_NGINX PATH_TO_POSTGRES_BIN
"""
import os
import secrets
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

import psycopg2
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

import local_smoke


def run(binary, pg_bin, work):
    data = work / "data"
    password = secrets.token_urlsafe(40)
    pwfile = work / "password"
    pwfile.write_text(password + "\n", encoding="ascii")
    ext = ".exe" if os.name == "nt" else ""

    def postgres(tool, *args):
        subprocess.run([str(pg_bin / (tool + ext)), "-D", str(data), *args], check=True)

    postgres("initdb", "--username=postgres", "--auth=scram-sha-256", "--encoding=UTF8",
             "--locale=C", "--pwfile=" + str(pwfile))
    pwfile.unlink()
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = str(sock.getsockname()[1])

    postgres("pg_ctl", "-l", str(work / "postgres.log"), "-o", f"-h 127.0.0.1 -p {port}", "-w", "start")
    try:
        conn = psycopg2.connect(host="127.0.0.1", port=port, user="postgres", password=password,
                                dbname="postgres", connect_timeout=5)
        try:
            conn.autocommit = True
            with conn.cursor() as cursor:
                for name in local_smoke.SERVICES:
                    cursor.execute("CREATE DATABASE civicsetu_" + name)
        finally:
            conn.close()
        env = dict(os.environ, SECRET_KEY=secrets.token_urlsafe(48), DB_ENGINE="django.db.backends.postgresql",
                   DB_HOST="127.0.0.1", DB_PORT=port, DB_USER="postgres", DB_PASSWORD=password,
                   TEST_ON_POSTGRES="True", TEST_DB_NAME="test_civicsetu_backend", PYTHONUTF8="1")
        for name in ("backend", *local_smoke.SERVICES):
            app = "backend" if name == "backend" else "services/" + name
            config = "config.settings.test_postgres" if name == "backend" else "config.settings"
            subprocess.run([sys.executable, "manage.py", "test", "--noinput"],
                           cwd=local_smoke.ROOT / app, check=True,
                           env=dict(env, DB_NAME="civicsetu_" + name, DJANGO_SETTINGS_MODULE=config))
        # Both databases exist only in this disposable loopback cluster.
        db_env = dict(env, PGHOST="127.0.0.1", PGPORT=port, PGUSER="postgres",
                      PGPASSWORD=password, DB_NAME="civicsetu_backend",
                      DJANGO_SETTINGS_MODULE="config.settings.base")
        def pg(tool, *args):
            subprocess.run([str(pg_bin / (tool + ext)), *args], check=True, env=db_env)

        def app(db, *args):
            subprocess.run([sys.executable, "manage.py", *args], cwd=local_smoke.ROOT / "backend",
                           check=True, env=dict(db_env, DB_NAME=db))

        source, restored = "civicsetu_backend", "civicsetu_restored"
        pg("createdb", source)
        app(source, "migrate", "--noinput", "--verbosity", "0")
        app(source, "shell", "-c", "from apps.core.models import HostedUpload; "
            "HostedUpload.objects.create(name='probe', data=b'qa', size=2)")
        archive = str(work / "probe.dump")
        pg("pg_dump", "-Fc", "-f", archive, source)
        pg("createdb", restored)
        pg("pg_restore", "--exit-on-error", "-d", restored, archive)
        app(restored, "migrate", "--check")
        app(restored, "shell", "-c", "from apps.core.models import HostedUpload; "
            "assert bytes(HostedUpload.objects.get(pk='probe').data) == b'qa'")
        print("Verified isolated PostgreSQL restore including upload bytes.", flush=True)

        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        private = work / "private.pem"
        public = work / "public.pem"
        private.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                              serialization.NoEncryption()))
        public.write_bytes(key.public_key().public_bytes(serialization.Encoding.PEM,
                                                        serialization.PublicFormat.SubjectPublicKeyInfo))
        local_smoke.main(binary, dict(env, JWT_PUBLIC_KEY_FILE=str(public)), private)
    finally:
        postgres("pg_ctl", "-m", "fast", "-w", "stop")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="civic-pg-") as folder:
        run(Path(sys.argv[1]).resolve(strict=True), Path(sys.argv[2]).resolve(strict=True), Path(folder))
