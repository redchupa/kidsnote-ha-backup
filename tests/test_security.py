"""Security and mobile regressions for the archive viewer.

The viewer holds a family's photos and notes, so every endpoint must stay behind
Home Assistant's admin-only Ingress and refuse anything outside the archive.
"""
import json
import re
import tempfile
import unittest
from pathlib import Path

from viewer import create_app

WEB = Path(__file__).resolve().parents[1] / "kidsnote_backup" / "web"
ADMIN = {"X-Remote-User-Groups": "system-admin"}
PROXY = {"REMOTE_ADDR": "172.30.32.2"}

GET_ENDPOINTS = [
    "/", "/api/settings", "/api/catalog", "/api/item?key=reports/1/2", "/api/board", "/api/calendar",
    "/api/stats", "/api/storage", "/api/media-months?owner=1", "/media-month/1/2026-11",
    "/api/backup/status", "/media/reports/1/2/a.jpg", "/media-zip/reports/1/2", "/assets/viewer.js",
]
POST_ENDPOINTS = [
    ("/api/settings", {"title": "x"}), ("/api/supplies/check", {"id": "a", "checked": True}),
    ("/api/stats/review", {"key": "reports/1/2", "reviewed": True}),
    ("/api/home-notes", {"owner": "1", "date": "2026-01-01", "memo": "x"}),
    ("/api/backup/trigger", {}),
]


class SecurityTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        report = self.root / "children" / "1" / "reports" / "2"
        report.mkdir(parents=True)
        (report / "a.jpg").write_bytes(b"img")
        (report / "meta.json").write_text(json.dumps({
            "date_written": "2026-11-18", "content": "<script>alert(1)</script>",
            "_local_attachments": [{"file": "a.jpg"}], "_comments": [],
        }), encoding="utf-8")
        (self.root / "secret.txt").write_text("outside", encoding="utf-8")
        (self.root / "status.json").write_text('{"last_success_at": "2026-11-20T00:00:00+00:00"}', encoding="utf-8")
        self.client = create_app(self.root).test_client()

    def get(self, path, headers=ADMIN, environ=PROXY):
        return self.client.get(path, headers=headers, environ_overrides=environ)

    def test_every_endpoint_requires_ingress_proxy_and_admin(self):
        for path in GET_ENDPOINTS:
            with self.subTest(path=path):
                with self.get(path, headers={}) as res:
                    self.assertEqual(res.status_code, 403)
                self.assertEqual(self.get(path, headers={"X-Remote-User-Groups": "system-users"}).status_code, 403)
                self.assertEqual(self.get(path, environ={"REMOTE_ADDR": "172.30.33.5"}).status_code, 403)
        for path, payload in POST_ENDPOINTS:
            with self.subTest(path=path):
                self.assertEqual(self.client.post(path, json=payload, environ_overrides=PROXY).status_code, 403)

    def test_paths_cannot_escape_the_archive(self):
        for path in [
            "/api/item?key=reports/1/../../secret", "/api/item?key=../secret.txt",
            "/media/reports/1/2/..%2F..%2Fsecret.txt", "/media/reports/1/2/meta.json",
            "/media-month/..%2F/2026-11", "/media-month/1/2026-11%2F..", "/media-zip/reports/1/..",
            "/assets/..%2Fviewer.py", "/api/stats?owner=../1", "/api/media-months?owner=1/..",
        ]:
            with self.subTest(path=path), self.get(path) as res:
                # Refused, or redirected to Flask's normalized path; never the file.
                self.assertIn(res.status_code, (308, 400, 403, 404))
                self.assertNotIn(b"outside", res.get_data())

    def test_writes_reject_unexpected_shapes(self):
        for path, payload in [
            ("/api/stats/review", {"key": "reports/1/../../x", "reviewed": True}),
            ("/api/stats/review", {"key": "albums/1/2", "reviewed": True}),
            ("/api/home-notes", {"owner": "1", "date": "2026-01-01", "flags": ["<img>"]}),
            ("/api/settings", {"theme": "javascript:alert(1)"}),
            ("/api/supplies/check", {"id": "x" * 301, "checked": True}),
        ]:
            with self.subTest(path=path, payload=payload):
                self.assertEqual(self.client.post(path, json=payload, headers=ADMIN,
                                                  environ_overrides=PROXY).status_code, 400)

    def test_large_request_bodies_are_refused(self):
        res = self.client.post("/api/home-notes", data="x" * 20000, headers={**ADMIN, "Content-Type": "application/json"},
                               environ_overrides=PROXY)
        self.assertEqual(res.status_code, 413)

    def test_security_headers(self):
        with self.get("/") as res:
            csp = res.headers["Content-Security-Policy"]
            headers = dict(res.headers)
        self.assertIn("default-src 'none'", csp)
        self.assertIn("script-src 'self'", csp)
        self.assertNotIn("unsafe-inline", csp)
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(headers["Referrer-Policy"], "no-referrer")

    def test_report_html_is_returned_as_text_for_safe_rendering(self):
        body = self.get("/api/item?key=reports/1/2").json["body"]
        self.assertIn("<script>", body)          # delivered as data, never as markup …

    def test_frontend_never_injects_markup(self):
        script = (WEB / "viewer.js").read_text(encoding="utf-8")
        for sink in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function"):
            with self.subTest(sink=sink):
                self.assertNotIn(sink, script)  # … because the UI only ever sets textContent
        html = (WEB / "index.html").read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"<script(?![^>]*\bsrc=)", html))   # no inline scripts
        self.assertNotIn(" on", re.sub(r"<!--.*?-->", "", html).replace(" one", ""))  # no inline handlers


class MobileTest(unittest.TestCase):
    css = (WEB / "viewer.css").read_text(encoding="utf-8")
    html = (WEB / "index.html").read_text(encoding="utf-8")

    def rule(self, selector):
        match = re.search(re.escape(selector) + r"\s*\{([^}]*)\}", self.css)
        self.assertIsNotNone(match, selector)
        return match.group(1)

    def test_page_scales_to_phone_width(self):
        self.assertIn('name="viewport" content="width=device-width, initial-scale=1"', self.html)
        self.assertNotIn("user-scalable=no", self.html)       # pinch zoom stays available

    def test_touch_targets_are_finger_sized(self):
        for selector in (".toggle-label", ".review-check", ".back"):
            with self.subTest(selector=selector):
                self.assertIn("min-height: 44px", self.rule(selector))
        self.assertIn("min-height: 36px", self.rule(".chip"))

    def test_layouts_collapse_on_narrow_screens(self):
        narrow = self.css[self.css.index("@media (max-width: 800px)"):]
        for selector in (".stat-tiles", ".guide-grid"):
            self.assertIn(selector, narrow)


if __name__ == "__main__":
    unittest.main()
