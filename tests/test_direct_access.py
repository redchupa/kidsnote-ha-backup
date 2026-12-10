"""Direct web port: off without a password, password-gated and read-only with one."""
import base64
import tempfile
import unittest
from pathlib import Path

import direct_access
from direct_access import DirectAccessGuard
from viewer import create_app

LAN = {"REMOTE_ADDR": "192.168.1.50"}
PASSWORD = "correct-horse"


def basic(password, user="any"):
    token = base64.b64encode(f"{user}:{password}".encode()).decode()
    return {"Authorization": f"Basic {token}"}


class DirectAccessTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def test_off_without_password(self):
        client = create_app(self.root).test_client()
        res = client.get("/", environ_overrides=LAN)
        self.assertEqual(res.status_code, 403)
        self.assertIn("web_password", res.get_data(as_text=True))
        # Spoofed Ingress headers do not help from another address.
        res = client.get("/api/settings", headers={"X-Remote-User-Groups": "system-admin"},
                         environ_overrides=LAN)
        self.assertEqual(res.status_code, 403)

    def test_short_password_keeps_it_off(self):
        client = create_app(self.root, direct_password="short").test_client()
        self.assertEqual(client.get("/", environ_overrides=LAN).status_code, 403)

    def test_password_required_and_read_only(self):
        client = create_app(self.root, direct_password=PASSWORD).test_client()
        res = client.get("/", environ_overrides=LAN)
        self.assertEqual(res.status_code, 401)
        self.assertIn("Basic", res.headers["WWW-Authenticate"])
        self.assertEqual(client.get("/", headers=basic("wrong-pass"), environ_overrides=LAN).status_code, 401)
        self.assertEqual(client.get("/", headers=basic(PASSWORD), environ_overrides=LAN).status_code, 200)
        self.assertEqual(client.get("/api/settings", headers=basic(PASSWORD), environ_overrides=LAN).status_code, 200)
        for path in ("/api/settings", "/api/backup/trigger", "/api/home-notes"):
            res = client.post(path, json={}, headers=basic(PASSWORD), environ_overrides=LAN)
            self.assertEqual(res.status_code, 403, path)

    def test_ingress_still_admin_only(self):
        client = create_app(self.root, direct_password=PASSWORD).test_client()
        proxy = {"REMOTE_ADDR": "172.30.32.2"}
        self.assertEqual(client.get("/", headers=basic(PASSWORD), environ_overrides=proxy).status_code, 403)
        ok = client.get("/", headers={"X-Remote-User-Groups": "system-admin"}, environ_overrides=proxy)
        self.assertEqual(ok.status_code, 200)

    def test_lockout_after_repeated_failures(self):
        now = [1000.0]
        guard = DirectAccessGuard(PASSWORD, clock=lambda: now[0])
        bad = basic("nope-nope")["Authorization"]
        good = basic(PASSWORD)["Authorization"]
        for _ in range(direct_access.MAX_FAILURES - 1):
            self.assertEqual(guard.check("10.0.0.9", bad), direct_access.DENIED)
        self.assertEqual(guard.check("10.0.0.9", bad), direct_access.LOCKED)
        self.assertEqual(guard.check("10.0.0.9", good), direct_access.LOCKED)
        self.assertEqual(guard.check("10.0.0.8", good), direct_access.OK)
        now[0] += direct_access.LOCKOUT_SECONDS + 1
        self.assertEqual(guard.check("10.0.0.9", good), direct_access.OK)

    def test_missing_header_is_not_a_failure(self):
        guard = DirectAccessGuard(PASSWORD)
        for _ in range(50):
            self.assertEqual(guard.check("10.0.0.7", None), direct_access.DENIED)
        self.assertEqual(guard.check("10.0.0.7", basic(PASSWORD)["Authorization"]), direct_access.OK)


if __name__ == "__main__":
    unittest.main()
