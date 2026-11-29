"""Kidsnote server load: schedule spread, request budgets and re-fetch rules.

Tens of thousands of installations share Kidsnote's servers, so these tests pin down
how often and how much one installation asks for.
"""
import json
import os
import tempfile
import time
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from threading import Event
from unittest.mock import patch

import app
import archive
from app import BackupController, first_run_delay
from archive import Archive, already_backed_up, settled
from pacing import RequestPacer

KST = timezone(timedelta(hours=9))
DAY = 24 * 3600


def iso(epoch_seconds):
    return datetime.fromtimestamp(epoch_seconds, timezone.utc).isoformat(timespec="seconds")


class ScheduleTest(unittest.TestCase):
    """An app update or Home Assistant reboot must not trigger a burst of syncs."""

    now = 1_800_000_000.0

    def delay(self, status, **kw):
        kw.setdefault("resuming", False)
        kw.setdefault("has_login", True)
        return first_run_delay(status, 24, self.now, **kw)

    def test_restart_after_recent_success_waits_for_the_regular_slot(self):
        status = {"state": "success", "last_success_at": "x", "finished_at": iso(self.now - 3 * 3600)}
        for _ in range(200):
            wait = self.delay(status)
            self.assertGreaterEqual(wait, 21 * 3600)                 # 24h after the last run …
            self.assertLessEqual(wait, 21 * 3600 + app.BACKUP_SPREAD_SECONDS)  # … plus jitter

    def test_partial_run_also_keeps_its_slot(self):
        status = {"state": "partial", "last_success_at": "x", "finished_at": iso(self.now - 3600)}
        self.assertGreater(self.delay(status), 20 * 3600)

    def test_overdue_restarts_are_spread_over_half_an_hour(self):
        status = {"state": "success", "last_success_at": "x", "finished_at": iso(self.now - 3 * DAY)}
        waits = [self.delay(status) for _ in range(500)]
        self.assertGreaterEqual(min(waits), 60)
        self.assertLessEqual(max(waits), app.STARTUP_STAGGER_SECONDS)
        self.assertGreater(max(waits) - min(waits), 20 * 60)           # really spread, not a spike

    def test_failed_or_stopped_runs_retry_soon_after_restart(self):
        for state in ("failed", "stopped"):
            status = {"state": state, "last_success_at": "x", "finished_at": iso(self.now - 60)}
            self.assertLessEqual(self.delay(status), app.STARTUP_STAGGER_SECONDS)

    def test_first_install_resume_and_no_login(self):
        self.assertLessEqual(self.delay({}), app.INITIAL_STAGGER_SECONDS)
        self.assertEqual(self.delay({"last_success_at": "x"}, resuming=True), 5.0)
        self.assertEqual(self.delay({"last_success_at": "x"}, has_login=False), 0.0)

    def test_unreadable_finish_time_counts_as_overdue(self):
        status = {"state": "success", "last_success_at": "x", "finished_at": "not a time"}
        self.assertLessEqual(self.delay(status), app.STARTUP_STAGGER_SECONDS)

    def test_interval_has_a_floor(self):
        self.assertEqual(app.effective_interval(1), app.MIN_INTERVAL_HOURS)
        self.assertEqual(app.effective_interval(24), 24)
        self.assertEqual(app.effective_interval(168), 168)


class ManualSyncTest(unittest.TestCase):
    def test_sync_now_waits_after_a_recent_run(self):
        controller = BackupController(RequestPacer(), last_finished=time.time() - 60)
        code, payload = controller.trigger()
        self.assertEqual(code, 429)
        self.assertEqual(payload["reason"], "recent")
        self.assertIn("분 후", payload["message"])
        self.assertFalse(controller.wake.is_set())

    def test_sync_now_allowed_after_the_gap(self):
        controller = BackupController(RequestPacer(), last_finished=time.time() - app.MANUAL_GAP_SECONDS - 1)
        self.assertEqual(controller.trigger()[0], 202)
        self.assertEqual(controller.trigger()[0], 409)                 # a second press is ignored

    def test_finishing_a_run_starts_the_gap(self):
        controller = BackupController(RequestPacer())
        controller.set_running(True)
        controller.set_running(False)
        self.assertEqual(controller.trigger()[0], 429)

    def test_server_cooldown_wins(self):
        pacer = RequestPacer()
        pacer.cooldown_until = time.time() + 3600
        self.assertEqual(BackupController(pacer).trigger()[1]["reason"], "cooldown")


class RefreshTest(unittest.TestCase):
    """Old, unchanged records are not re-requested every week."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name) / "31"
        self.folder.mkdir()

    def saved(self, written, modified):
        meta = {"date_written": written, "modified": modified, "num_comments": 0,
                "_comments": [], "_local_attachments": []}
        (self.folder / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
        (self.folder / "note.txt").write_text("x", encoding="utf-8")
        old = time.time() - 30 * DAY                                  # saved a month ago
        os.utime(self.folder / "meta.json", (old, old))
        return {"date_written": written, "modified": modified, "num_comments": 0}

    def test_old_unchanged_record_is_not_refetched(self):
        item = self.saved("2025-03-02", "2025-03-02T15:00:00+09:00")
        self.assertTrue(already_backed_up(self.folder, item))

    def test_recent_record_is_still_rechecked_weekly(self):
        recent = (datetime.now(KST).date() - timedelta(days=10)).isoformat()
        item = self.saved(recent, recent + "T15:00:00+09:00")
        self.assertFalse(already_backed_up(self.folder, item))

    def test_changed_comment_count_is_refetched(self):
        item = self.saved("2025-03-02", "2025-03-02T15:00:00+09:00")
        self.assertFalse(already_backed_up(self.folder, {**item, "num_comments": 1}))

    def test_edited_record_is_refetched(self):
        item = self.saved("2025-03-02", "2025-03-02T15:00:00+09:00")
        self.assertFalse(already_backed_up(self.folder, {**item, "modified": "2025-03-05T09:00:00+09:00"}))


class FakeClient:
    def __init__(self):
        self.calls = []
        self.pacer = RequestPacer()

    def json_any(self, url):
        self.calls.append(url)
        return [{"date": "2026-01-10", "temperature": 36.5}] if "2026-01" in url else []


class MonthlyBudgetTest(unittest.TestCase):
    """Months that ended long ago are fetched once, not every day."""

    def run_temperatures(self, root, client):
        arch = Archive(client, root, Event())
        with patch("archive.datetime") as clock:
            clock.now.return_value = datetime(2026, 11, 23, 12, 0, tzinfo=KST)
            clock.fromisoformat = datetime.fromisoformat
            arch.monthly_temperatures("12", "1", root / "children/1/temperatures",
                                      date(2025, 12, 1), "temperatures/1")
        return arch

    def test_settled_months_are_skipped_on_later_runs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first = FakeClient()
            self.run_temperatures(root, first)
            self.assertEqual(len(first.calls), 12)                     # 2025-12 … 2026-11
            (root / "checkpoint.json").unlink(missing_ok=True)         # as after a successful run
            second = FakeClient()
            self.run_temperatures(root, second)
            months = [url.split("measured_month=")[1] for url in second.calls]
            self.assertEqual(months, ["2026-10", "2026-11"])           # only months that can still change
            self.assertTrue((root / "children/1/temperatures/2026-01/meta.json").is_file())

    def test_settled(self):
        today = date(2026, 11, 23)
        self.assertTrue(settled("2026-09", today))
        self.assertFalse(settled("2026-10", today))
        self.assertFalse(settled("2026-11", today))
        self.assertTrue(settled("2025-12", today))

    def test_unreadable_marker_means_fetch_again(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            (folder / archive.FETCHED_MONTHS).write_text("{broken", encoding="utf-8")
            self.assertEqual(archive.read_fetched_months(folder), set())
            (folder / archive.FETCHED_MONTHS).write_text('{"months": ["2026-01", "../x", 5]}', encoding="utf-8")
            self.assertEqual(archive.read_fetched_months(folder), {"2026-01"})


class PacingBudgetTest(unittest.TestCase):
    def test_requests_are_at_least_one_second_apart(self):
        pacer = RequestPacer()
        stamps = []
        with patch("pacing.time.monotonic", side_effect=lambda: stamps[-1] if stamps else 0.0), \
             patch.object(pacer.stop, "wait", side_effect=lambda seconds: stamps.append(
                 (stamps[-1] if stamps else 0.0) + seconds) or False):
            for _ in range(5):
                pacer.wait()
        gaps = [b - a for a, b in zip(stamps, stamps[1:]) if b > a]
        self.assertTrue(all(gap >= 1.0 for gap in gaps))

    def test_rate_limit_pauses_for_at_least_an_hour(self):
        from pacing import RequestDeferred
        pacer = RequestPacer()
        with self.assertRaises(RequestDeferred):
            pacer.check_response(429, None)
        self.assertGreaterEqual(pacer.cooldown_until - time.time(), 3599)


if __name__ == "__main__":
    unittest.main()
