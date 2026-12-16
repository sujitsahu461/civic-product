"""Loopback-only release checks. Supply an axe.min.js path and installed browser channel."""
import sys
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

dist = Path(__file__).resolve().parents[1] / "frontend/web/dist"


class Static(SimpleHTTPRequestHandler):
    def do_GET(self):
        if not Path(self.translate_path(self.path)).is_file():
            self.path = "/index.html"
        super().do_GET()

    def log_message(self, *args):
        pass


def check(page, url, axe, baseline):
    errors = []
    ready = True
    audit = "ok"
    page.on("pageerror", lambda error: errors.append(type(error).__name__))

    def intercept(route):
        address = route.request.url
        if not address.startswith(url + "/"):
            return route.abort()
        if address == url + "/readyz":
            return route.fulfill(status=200 if ready else 503, json={"status": "ok" if ready else "unavailable"})
        if "/api/v1/auth/me/" in address:
            return route.fulfill(json={"role": "SUPER_ADMIN", "full_name": "Test admin"})
        if "/api/v1/audit-logs/" in address:
            if audit == "empty":
                return route.fulfill(json={"results": []})
            if audit == "offline":
                return route.abort()
            return route.fulfill(json={"results": [{"public_id": "qa", "action": "TEST_EVENT",
                "actor_role": "SUPER_ADMIN", "entity_type": "Test", "created_at": "2026-01-01T00:00:00Z"}]})
        if "/api/" in address:
            return route.fulfill(status=503, json={"detail": "Test offline"})
        return route.continue_()

    page.route("**/*", intercept)
    page.goto(url)
    page.locator("h1").first.wait_for()
    print("Home headings", page.locator("h1").count(), flush=True)
    overflow = []
    for width in (320, 375, 390, 425, 768, 1024, 1280, 1440, 1920):
        page.set_viewport_size({"width": width, "height": 850})
        if page.evaluate("document.documentElement.scrollWidth > innerWidth"):
            overflow.append(width)
    print("Home overflow", overflow)
    page.add_script_tag(path=str(axe))
    issues = page.evaluate("""async () => (await axe.run()).violations.map(v =>
        [v.id, v.nodes.length, v.nodes[0].target])""")
    print("Home axe", issues, flush=True)
    if baseline:
        return
    assert not overflow
    assert not issues
    assert page.locator("h1").count() == 1
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    assert page.evaluate("document.activeElement.id") == "hero"
    for path in ("/login/citizen", "/signup/citizen", "/track", "/citizen/submit",
                 "/map", "/reset-password", "/authority/dashboard", "/superadmin/dashboard", "/missing"):
        page.goto(url + path)
        page.wait_for_function("""() => document.body.innerText.trim().length > 10 &&
            !document.body.innerText.includes('Initializing')""")
        if path.endswith("/dashboard"):
            page.wait_for_url("**/login/" + path.split("/")[1])
        if path == "/missing":
            page.get_by_text("Page not found").wait_for()
        if path == "/signup/citizen":
            for section in ("privacy", "terms"):
                page.locator('a[href="/testing.html#' + section + '"]').wait_for()
        assert not page.get_by_text("Could not open this page").count()
        print("Rendered", path, flush=True)
    page.evaluate("localStorage.setItem('civicsetu_access_token','synthetic')")
    page.goto(url + "/superadmin/dashboard")
    page.get_by_role("button", name="View audit logs").click()
    page.get_by_text("TEST_EVENT", exact=True).wait_for()
    page.keyboard.press("Escape")
    page.locator("dialog").wait_for(state="hidden")
    for audit, message in (("empty", "No events recorded."), ("offline", "Could not load events.")):
        page.get_by_role("button", name="View audit logs").click()
        page.locator("dialog").get_by_text(message).wait_for()
        page.keyboard.press("Escape")
        page.locator("dialog").wait_for(state="hidden")
    page.get_by_role("button", name="Check readiness").click()
    for ready, message in ((True, "Ready"), (False, "Unavailable")):
        page.get_by_role("button", name="Run readiness check").click()
        page.get_by_role("status").get_by_text(message, exact=True).or_(
            page.get_by_text(message, exact=True)).first.wait_for()
    assert not errors, errors


if __name__ == "__main__":
    assert (dist / "index.html").is_file()
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(Static, directory=str(dist))) as server, sync_playwright() as pw:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(channel=sys.argv[2])
        try:
            check(browser.new_page(reduced_motion="reduce"), "http://127.0.0.1:" + str(server.server_port),
                  Path(sys.argv[1]), "--baseline" in sys.argv)
        finally:
            browser.close()
            server.shutdown()
