"""Checks on the Firebase Realtime Database rules and the public config.

These are static checks: they prove the rule file is valid JSON and that the
dangerous old patterns are gone. They do NOT prove the rules behave correctly on
a live database - that needs the Firebase Rules Playground or Emulator, which is
not available here. Anything unverified is labelled as such in the docs.
"""
import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
RULES = ROOT / "firebase" / "database.rules.json"
CONFIG = ROOT / "site" / "config.js"


class RulesFileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = RULES.read_text(encoding="utf-8")
        cls.rules = json.loads(cls.text)["rules"]

    def test_root_is_locked(self):
        self.assertIs(self.rules[".read"], False)
        self.assertIs(self.rules[".write"], False)

    def test_admins_list_is_not_client_writable(self):
        admins = self.rules["admins"]
        self.assertIs(admins[".read"], False)
        self.assertIs(admins[".write"], False)

    def test_public_reviews_are_readable(self):
        self.assertIs(self.rules["public"]["reviews"][".read"], True)

    def test_public_reviews_write_is_admin_only(self):
        rule = self.rules["public"]["reviews"]["$rid"][".write"]
        self.assertIn("root.child('admins')", rule)
        self.assertIn("auth != null", rule)
        self.assertNotEqual(rule.strip(), "true")

    def test_visitor_can_only_read_own_submissions(self):
        read = self.rules["submissions"]["$uid"][".read"]
        self.assertIn("auth.uid === $uid", read)

    def test_bulk_submissions_read_is_admin_only(self):
        read = self.rules["submissions"][".read"]
        self.assertIn("root.child('admins')", read)

    def test_visitor_cannot_set_own_status(self):
        status = self.rules["submissions"]["$uid"]["$rid"]["status"][".validate"]
        self.assertIn("newData.val() === 'new'", status)
        self.assertIn("root.child('admins')", status)

    def test_admin_reply_needs_admin(self):
        reply = self.rules["submissions"]["$uid"]["$rid"]["admin_reply"][".validate"]
        self.assertIn("root.child('admins')", reply)

    def test_unknown_fields_rejected(self):
        other = self.rules["submissions"]["$uid"]["$rid"]["$other"][".validate"]
        self.assertIs(other, False)

    def test_legacy_paths_are_read_only(self):
        legacy = self.rules["legacy"]
        self.assertIs(legacy[".write"], False)
        for path in ("reviews", "support", "updates"):
            self.assertIs(legacy[path][".write"], False, path)

    def test_no_publicly_writable_path_anywhere(self):
        """The old database had a public write path (wk). None may come back."""
        for name, node in self.rules.items():
            if name.startswith("."):
                continue
            if isinstance(node, dict) and node.get(".write") is True:
                self.fail(f"path {name} is publicly writable")

    def test_no_password_field_in_rules(self):
        lowered = self.text.lower()
        for word in ("password", "secret", "token"):
            self.assertNotIn(word, lowered)

    def test_validation_limits_present(self):
        msg = self.rules["submissions"]["$uid"]["$rid"]["message"][".validate"]
        self.assertIn("1500", msg)
        rating = self.rules["submissions"]["$uid"]["$rid"]["rating"][".validate"]
        self.assertIn(">= 1", rating)
        self.assertIn("<= 5", rating)


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.text = CONFIG.read_text(encoding="utf-8")

    def test_database_url_kept_from_old_project(self):
        self.assertIn("jammu-student-hub-default-rtdb.asia-southeast1.firebasedatabase.app", self.text)

    def test_project_id_kept(self):
        self.assertIn('projectId: "jammu-student-hub"', self.text)

    def test_no_secret_looking_values(self):
        self.assertNotRegex(self.text, r"AIza[0-9A-Za-z_\-]{20,}")  # no API key committed here
        for word in ("private_key", "serviceAccount", "ghp_", "refresh_token"):
            self.assertNotIn(word, self.text)

    def test_expected_keys_present(self):
        for key in ("apiKey", "authDomain", "databaseURL", "projectId", "appId"):
            self.assertIn(key, self.text)


class GeneratedPageTests(unittest.TestCase):
    def test_admin_page_is_noindex(self):
        admin = ROOT / "site" / "admin.html"
        if not admin.exists():
            self.skipTest("admin.html not built yet")
        html = admin.read_text(encoding="utf-8")
        self.assertIn('name="robots" content="noindex', html)
        self.assertIn("admin.js", html)

    def test_admin_page_not_in_sitemap(self):
        sitemap = ROOT / "site" / "sitemap.xml"
        if not sitemap.exists():
            self.skipTest("sitemap not built yet")
        self.assertNotIn("admin.html", sitemap.read_text(encoding="utf-8"))

    def test_contact_page_shows_reviews(self):
        contact = ROOT / "site" / "contact.html"
        if not contact.exists():
            self.skipTest("contact.html not built yet")
        html = contact.read_text(encoding="utf-8")
        self.assertIn('id="reviews"', html)
        self.assertIn("reviews.js", html)


if __name__ == "__main__":
    unittest.main()
