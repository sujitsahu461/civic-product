"""Start the local demo server and open CivicSetu on a single USB Android phone."""
import hashlib
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import time
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / ".local" / "phone"
API = ROOT / "backend"
APK = ROOT / "CivicSetu-Phone-USB.apk"
ADB = Path(os.environ["LOCALAPPDATA"]) / "Android/Sdk/platform-tools/adb.exe"
PORT = "tcp:8000"


def adb(*args):
    return subprocess.run([ADB, "-d", *args], stdout=subprocess.PIPE,
                          text=True, check=True, timeout=180).stdout.strip()


def start(check=False):
    if not check:
        expected = APK.with_suffix(".apk.sha256").read_text().split()[0]
        if hashlib.sha256(APK.read_bytes()).hexdigest() != expected:
            raise SystemExit("APK checksum mismatch. Installation cancelled.")
        print("Unlock your phone, connect the USB data cable and allow USB debugging on this PC.")
        subprocess.run([ADB, "start-server"], check=True)
        try:
            subprocess.run([ADB, "-d", "wait-for-device"], check=True, timeout=90)
        except subprocess.TimeoutExpired:
            raise SystemExit("No USB phone authorized. Check the cable and USB debugging prompt, then retry.")
        if adb("get-state") != "device":
            raise SystemExit("Connect one authorized Android phone and try again.")
        print("Phone:", adb("shell", "getprop", "ro.product.model"))
        abis = adb("shell", "getprop", "ro.product.cpu.abilist").split(",")
        if not {"arm64-v8a", "armeabi-v7a"}.intersection(abis) or int(adb("shell", "getprop", "ro.build.version.sdk")) < 24:
            raise SystemExit("This build requires an ARM Android phone with Android 7 or later.")

    with socket.socket() as probe:
        try:
            probe.bind(("127.0.0.1", 8000))
        except OSError:
            raise SystemExit("Port 8000 is busy. Close the previous server window before starting again.")
    DATA.mkdir(parents=True, exist_ok=True)
    key = DATA / "phone-secret"
    if not key.exists():
        with key.open("x") as out:
            out.write(secrets.token_urlsafe(48))
    env = dict(os.environ, SECRET_KEY=key.read_text(), DJANGO_SETTINGS_MODULE="config.settings.dev",
               DB_ENGINE="django.db.backends.sqlite3", DB_NAME=str(DATA / "demo.sqlite3"),
               MEDIA_ROOT=str(DATA / "media"), EMAIL_HOST_USER="", PYTHONUTF8="1",
               EMAIL_BACKEND="django.core.mail.backends.console.EmailBackend")
    manage = [sys.executable, "manage.py"]
    subprocess.run([*manage, "migrate", "--noinput"], cwd=API, env=env, check=True)
    server = subprocess.Popen([*manage, "runserver", "127.0.0.1:8000", "--noreload"], cwd=API, env=env)
    reverse = False
    try:
        for _ in range(60):
            time.sleep(0.5)
            if server.poll() is not None:
                raise SystemExit("Django stopped. Check that port 8000 is available.")
            try:
                with urllib.request.urlopen("http://127.0.0.1:8000/healthz", timeout=2) as response:
                    if json.load(response).get("status") == "ok":
                        break
            except OSError:
                pass
        else:
            raise SystemExit("The local API did not start.")
        print("Local API ready.")
        if check:
            return
        print("Installing CivicSetu. Approve installation on your phone if prompted.")
        print(adb("install", "-r", str(APK)))
        if not any(line.split()[-2:] == [PORT, PORT] for line in adb("reverse", "--list").splitlines()):
            adb("reverse", "--no-rebind", PORT, PORT)
            reverse = True
        package = "com.civicsetu.mobile"
        result = adb("shell", "am", "start", "-W", "-n", package + "/.MainActivity")
        print(result)
        time.sleep(6)
        if "Error:" in result or not subprocess.run(
            [ADB, "-d", "shell", "pidof", package], capture_output=True, timeout=10
        ).stdout.strip():
            raise SystemExit("CivicSetu did not stay open. Keep the phone connected for diagnosis.")
        print("Keep this window open and USB connected. Press Ctrl+C here to stop.")
        print("Use the tracking code from a complaint filed in this local database.")
        server.wait()
    finally:
        if server.poll() is None:
            server.terminate()
            server.wait()
        if reverse:
            subprocess.run([ADB, "-d", "reverse", "--remove", PORT], timeout=10)


if __name__ == "__main__":
    try:
        start(check="--check" in sys.argv)
    except KeyboardInterrupt:
        pass
    except (OSError, subprocess.SubprocessError) as exc:
        print(getattr(exc, "stdout", "") or "")
        raise SystemExit(str(exc))
