"""Tests for tools/migrate_firebase.py - the old-to-new Firebase data mapping.

The migration only produces a JSON file. These tests make sure it never publishes
an old review, never drops a record silently, and gives the same output twice.
"""
import json
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import migrate_firebase as m  # noqa: E402

OLD = {
    "reviews": {
        "-Nabc1": {"message": "Very useful site for syllabus", "rating": 5, "created_at": 1700000000000, "name": "Ravi"},
        "-Nabc2": {"text": "Helped me find papers", "stars": 4, "time": 1700000100000},
        "-Nabc3": {"message": "abc"},                # too short -> skipped
        "-Nabc4": "not an object",                    # skipped
    },
    "support": {
        "-Ns1": {"message": "Please add class 11 physics papers", "contact": "a@example.com", "created_at": 1700000200000},
        "-Ns2": {"message": "Where is the date sheet?", "reply": "It is on the date sheets page", "time": 1700000300000},
    },
    "updates": {
        "-Nu1": {"title": "Winter vacation notice", "body": "Schools closed from 15 December", "date": 1700000400000},
    },
    "settings": {"site": "demo"},
    "wk": {"secret": "old public write path"},
    "schools": {"-Nschool": {"name": "Example High School"}},
}


class MappingTests(unittest.TestCase):
    def test_reviews_become_pending_submissions(self):
        payload, report = m.build(OLD)
        subs = payload["submissions"][m.LEGACY_UID]
        reviews = [v for v in subs.values() if v["type"] == "review"]
        self.assertEqual(report["reviews_mapped"], 2)
        for item in reviews:
            self.assertEqual(item["status"], "new")
            self.assertNotIn("approved", item)

    def test_nothing_is_auto_published(self):
        payload, report = m.build(OLD)
        self.assertEqual(report["published_reviews"], 0)
        self.assertNotIn("public", payload)

    def test_rating_and_contact_preserved(self):
        payload, _ = m.build(OLD)
        subs = payload["submissions"][m.LEGACY_UID].values()
        ratings = sorted(v["rating"] for v in subs if "rating" in v)
        self.assertEqual(ratings, [4, 5])
        self.assertTrue(any(v.get("contact") == "a@example.com" for v in subs))

    def test_timestamps_preserved(self):
        payload, _ = m.build(OLD)
        times = sorted(v["created_at"] for v in payload["submissions"][m.LEGACY_UID].values())
        self.assertEqual(times, [1700000000000, 1700000100000, 1700000200000, 1700000300000])

    def test_admin_reply_becomes_resolved(self):
        payload, _ = m.build(OLD)
        subs = payload["submissions"][m.LEGACY_UID].values()
        resolved = [v for v in subs if v.get("status") == "resolved"]
        self.assertEqual(len(resolved), 1)
        self.assertIn("admin_reply", resolved[0])

    def test_bad_records_reported_not_dropped_silently(self):
        _, report = m.build(OLD)
        skipped_ids = {rid for rid, _ in report["skipped"]}
        self.assertIn("-Nabc3", skipped_ids)
        self.assertIn("-Nabc4", skipped_ids)

    def test_untouched_paths_listed(self):
        _, report = m.build(OLD)
        self.assertIn("wk", report["paths_left_untouched"])
        self.assertIn("schools", report["paths_left_untouched"])
        self.assertIn("settings", report["paths_left_untouched"])

    def test_updates_only_with_flag(self):
        payload_without, _ = m.build(OLD, include_content=False)
        self.assertNotIn("content", payload_without)
        payload_with, report = m.build(OLD, include_content=True)
        self.assertEqual(report["notices_mapped"], 1)
        self.assertIn("notices", payload_with["content"])

    def test_migrated_from_keeps_original_id(self):
        payload, _ = m.build(OLD)
        sources = {v["migrated_from"] for v in payload["submissions"][m.LEGACY_UID].values()}
        self.assertIn("reviews/-Nabc1", sources)
        self.assertIn("support/-Ns1", sources)

    def test_message_length_respected(self):
        long_msg = "x" * 5000
        payload, _ = m.build({"reviews": {"-Nlong": {"message": long_msg, "rating": 3}}})
        item = list(payload["submissions"][m.LEGACY_UID].values())[0]
        self.assertEqual(len(item["message"]), m.MAX_MESSAGE)

    def test_idempotent(self):
        first, _ = m.build(OLD, include_content=True)
        second, _ = m.build(OLD, include_content=True)
        self.assertEqual(json.dumps(first, sort_keys=True), json.dumps(second, sort_keys=True))

    def test_empty_database_gives_empty_payload(self):
        payload, report = m.build({})
        self.assertEqual(payload, {})
        self.assertEqual(report["reviews_mapped"], 0)


class CommandLineTests(unittest.TestCase):
    def test_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = pathlib.Path(tmp) / "old.json"
            dst = pathlib.Path(tmp) / "out.json"
            src.write_text(json.dumps(OLD), encoding="utf-8")
            code = m.main(["--in", str(src), "--out", str(dst)])
            self.assertEqual(code, 0)
            self.assertFalse(dst.exists())

    def test_apply_writes_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = pathlib.Path(tmp) / "old.json"
            dst = pathlib.Path(tmp) / "out.json"
            src.write_text(json.dumps(OLD), encoding="utf-8")
            code = m.main(["--in", str(src), "--out", str(dst), "--apply"])
            self.assertEqual(code, 0)
            self.assertTrue(dst.exists())
            written = json.loads(dst.read_text(encoding="utf-8"))
            self.assertIn("submissions", written)

    def test_missing_input_is_an_error(self):
        code = m.main(["--in", "/nonexistent/old.json"])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
