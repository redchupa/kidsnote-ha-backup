import io
import json
import tempfile
import unittest
from pathlib import Path
from urllib.parse import unquote
from zipfile import ZipFile

import viewer
from viewer import create_app


class BackupFilesTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        child = self.root / "children" / "7"
        child.mkdir(parents=True)
        (child / "profile.json").write_text('{"name": "우하린"}', encoding="utf-8")

        album = child / "albums" / "10"
        album.mkdir(parents=True)
        (album / "a.jpg").write_bytes(b"A" * 1000)
        (album / "b.mp4").write_bytes(b"V" * 3000)
        (album / "meta.json").write_text(json.dumps({
            "date_written": "2026-11-18",
            "_local_attachments": [{"file": "a.jpg", "original_name": "소풍.jpg"},
                                   {"file": "b.mp4", "original_name": "소풍.mp4"}],
        }), encoding="utf-8")

        report = child / "reports" / "20"
        report.mkdir(parents=True)
        (report / "c.jpg").write_bytes(b"C" * 500)
        (report / "d.jpg").write_bytes(b"D" * 500)
        (report / "plan.pdf").write_bytes(b"%PDF")
        (report / "meta.json").write_text(json.dumps({
            "date_written": "2026-10-02",
            "_local_attachments": [{"file": "c.jpg", "original_name": "소풍.jpg"},
                                   {"file": "plan.pdf", "original_name": "plan.pdf"}],
            "_comments": [{"_local_attachments": [{"file": "d.jpg"}]}],
        }), encoding="utf-8")
        (self.root / "status.json").write_text(
            '{"state": "success", "last_success_at": "2026-11-28T10:00:00+00:00"}', encoding="utf-8")
        self.client = create_app(self.root).test_client()

    def get(self, path):
        return self.client.get(path, headers={"X-Remote-User-Groups": "system-admin"},
                               environ_overrides={"REMOTE_ADDR": "172.30.32.2"})

    def test_addon_folder_from_hostname(self):
        self.assertEqual(viewer.addon_folder("a0d7b954-kidsnote-backup"), "a0d7b954_kidsnote_backup")
        self.assertEqual(viewer.addon_folder("local-kidsnote-backup"), "local_kidsnote_backup")
        self.assertEqual(viewer.addon_folder("DESKTOP-1"), "")

    def test_storage_summary(self):
        data = self.get("/api/storage").json
        self.assertEqual(data["owners"], [{"id": "7", "name": "우하린"}])
        usage = data["usage"]
        self.assertEqual((usage["photos"], usage["videos"]), (3, 1))
        self.assertGreaterEqual(usage["files"], 3)      # meta.json files, pdf, profile
        self.assertGreater(usage["bytes"], 5000)
        self.assertIn("free", usage)

    def test_months_listing(self):
        data = self.get("/api/media-months?owner=7").json
        self.assertEqual(data["months"], [
            {"month": "2026-11", "photos": 1, "videos": 1, "bytes": 4000},
            {"month": "2026-10", "photos": 2, "videos": 0, "bytes": 1000},
        ])
        self.assertEqual(self.get("/api/media-months?owner=x").status_code, 400)
        self.assertEqual(self.get("/api/media-months?owner=99").json["months"], [])

    def test_month_zip_streams_originals_in_date_order(self):
        response = self.get("/media-month/7/2026-10")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "application/zip")
        disposition = response.headers["Content-Disposition"]
        self.assertIn('filename="kidsnote_2026-10.zip"', disposition)
        self.assertIn("우하린_2026-10_사진영상.zip", unquote(disposition))
        with ZipFile(io.BytesIO(response.get_data())) as bundle:
            names = bundle.namelist()
            self.assertEqual(names, ["2026-10-02_알림장_소풍.jpg", "2026-10-02_알림장_d.jpg"])
            self.assertEqual(bundle.read(names[0]), b"C" * 500)
            self.assertIsNone(bundle.testzip())

        with ZipFile(io.BytesIO(self.get("/media-month/7/2026-11").get_data())) as bundle:
            self.assertEqual(sorted(bundle.namelist()), ["2026-11-18_앨범_소풍.jpg", "2026-11-18_앨범_소풍.mp4"])

    def test_month_zip_rejects_bad_or_empty_requests(self):
        self.assertEqual(self.get("/media-month/7/2026-09").status_code, 404)
        self.assertEqual(self.get("/media-month/7/2026-13").status_code, 404)
        self.assertEqual(self.get("/media-month/x/2026-10").status_code, 404)
        self.assertEqual(self.client.get("/media-month/7/2026-10").status_code, 403)

    def test_month_zip_waits_for_a_finished_backup(self):
        (self.root / "status.json").write_text('{"state": "running"}', encoding="utf-8")
        response = self.get("/media-month/7/2026-10")
        self.assertEqual(response.status_code, 409)
        self.assertIn("첫 백업", response.json["message"])

        class Running:
            def snapshot(self):
                return {"running": True}

        (self.root / "status.json").write_text('{"last_success_at": "2026-11-28T10:00:00+00:00"}', encoding="utf-8")
        busy = create_app(self.root, backup_controller=Running()).test_client()
        response = busy.get("/media-month/7/2026-10", headers={"X-Remote-User-Groups": "system-admin"},
                            environ_overrides={"REMOTE_ADDR": "172.30.32.2"})
        self.assertEqual(response.status_code, 409)
        self.assertIn("동기화 중", response.json["message"])

    def test_zip_names_are_deduplicated(self):
        used = set()
        first = viewer.safe_zip_name("2026-10-02_알림장_a.jpg", "a.jpg", used)
        second = viewer.safe_zip_name("2026-10-02_알림장_a.jpg", "a.jpg", used)
        self.assertEqual((first, second), ("2026-10-02_알림장_a.jpg", "2026-10-02_알림장_a_2.jpg"))


if __name__ == "__main__":
    unittest.main()
