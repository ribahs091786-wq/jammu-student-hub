import json
import unittest
from pathlib import Path

from pipeline.validate_data import (ROOT, check_verification_rules, validate_registry,
                                    validate_schema, load_json)


def make_doc(**over):
    """In-memory TEST FIXTURE only. Never written to /data."""
    doc = {
        "id": "test-fixture-record", "title": "Test fixture", "board_id": "jkbose",
        "region_id": "jammu-division", "document_type": "syllabus", "class": 10,
        "subject": None, "district_id": None, "academic_year": "2025-26", "publication_date": None,
        "source": {"source_id": "jkbose-main", "source_name": "JKBOSE", "trust_level": "official_primary"},
        "original_url": "https://example.invalid/x.pdf", "last_checked": "2000-01-01",
        "last_updated": "2000-01-01", "sha256": "a" * 64,
        "verification": {"status": "OFFICIAL_NOT_FULLY_VERIFIED", "reason": "fixture", "conflicts": []},
        "version": {"number": 1, "supersedes": None, "superseded_by": None},
        "extraction": {"method": "pdf_text", "machine_extracted": True, "metadata_confidence": "high"},
        "review": {"state": "not_required", "reviewer": None, "reviewed_at": None},
    }
    for k, v in over.items():
        doc[k] = v
    return doc


class RegistryTests(unittest.TestCase):
    def test_registry_valid(self):
        self.assertEqual(validate_registry(), [])

    def test_no_source_active_before_checks(self):
        for s in load_json("data/registry/sources.json")["sources"]:
            self.assertFalse(s["active"], s["id"])

    def test_jammu_division_has_exactly_ten_districts(self):
        regions = {r["id"]: r for r in load_json("data/registry/regions.json")["regions"]}
        ids = {d["id"] for d in regions["jammu-division"]["districts"]}
        self.assertEqual(ids, {"jammu", "samba", "kathua", "udhampur", "reasi", "ramban",
                               "doda", "kishtwar", "rajouri", "poonch"})

    def test_initial_scope_is_classes_6_to_12(self):
        self.assertEqual(load_json("config/platform.json")["initial_scope"]["classes"], list(range(6, 13)))

    def test_only_jkbose_board_active(self):
        active = [b["id"] for b in load_json("data/registry/boards.json")["boards"] if b["status"] == "active"]
        self.assertEqual(active, ["jkbose"])

    def test_all_source_urls_https(self):
        for s in load_json("data/registry/sources.json")["sources"]:
            self.assertTrue(s["base_url"].startswith("https://"))

    def test_config_forbids_ocr_auto_verify_and_captcha_bypass(self):
        cfg = load_json("config/platform.json")
        self.assertFalse(cfg["verification"]["ocr_can_auto_verify"])
        self.assertFalse(cfg["crawl"]["bypass_captcha_or_auth"])
        self.assertTrue(cfg["crawl"]["respect_robots_txt"])


class SchemaTests(unittest.TestCase):
    def setUp(self):
        self.schema = load_json("schemas/document.schema.json")

    def test_valid_fixture_passes(self):
        self.assertEqual(validate_schema(make_doc(), self.schema), [])

    def test_missing_source_rejected(self):
        d = make_doc()
        del d["source"]
        self.assertTrue(validate_schema(d, self.schema))

    def test_bad_status_rejected(self):
        d = make_doc()
        d["verification"]["status"] = "100_PERCENT_ACCURATE"
        self.assertTrue(validate_schema(d, self.schema))

    def test_http_url_rejected(self):
        self.assertTrue(validate_schema(make_doc(original_url="http://insecure.example/x"), self.schema))

    def test_class_out_of_range_rejected(self):
        self.assertTrue(validate_schema(make_doc(**{"class": 13}), self.schema))

    def test_all_schema_files_are_valid_json(self):
        for f in (ROOT / "schemas").glob("*.json"):
            json.loads(f.read_text(encoding="utf-8"))


class VerificationRuleTests(unittest.TestCase):
    def test_ocr_cannot_be_verified_without_human(self):
        d = make_doc()
        d["verification"]["status"] = "VERIFIED_OFFICIAL"
        d["extraction"] = {"method": "ocr", "machine_extracted": True, "metadata_confidence": "medium"}
        self.assertTrue(check_verification_rules(d))

    def test_ocr_can_be_verified_after_human_approval(self):
        d = make_doc()
        d["verification"]["status"] = "VERIFIED_OFFICIAL"
        d["extraction"] = {"method": "ocr", "machine_extracted": True, "metadata_confidence": "medium"}
        d["review"] = {"state": "approved", "reviewer": "admin", "reviewed_at": "2000-01-02"}
        self.assertEqual(check_verification_rules(d), [])

    def test_low_confidence_cannot_auto_verify(self):
        d = make_doc()
        d["verification"]["status"] = "VERIFIED_OFFICIAL"
        d["extraction"]["metadata_confidence"] = "low"
        self.assertTrue(check_verification_rules(d))

    def test_conflicts_block_verified(self):
        d = make_doc()
        d["verification"]["status"] = "VERIFIED_OFFICIAL"
        d["verification"]["conflicts"] = ["date mismatch"]
        self.assertTrue(check_verification_rules(d))

    def test_supplementary_cannot_be_official(self):
        d = make_doc()
        d["source"]["trust_level"] = "supplementary"
        self.assertTrue(check_verification_rules(d))

    def test_superseded_needs_replacement_pointer(self):
        d = make_doc()
        d["verification"]["status"] = "SUPERSEDED"
        self.assertTrue(check_verification_rules(d))


def _lum(hex_color):
    h = hex_color.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]


def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


class DesignTokenTests(unittest.TestCase):
    def test_text_pairs_meet_wcag_aa(self):
        t = load_json("docs/design/tokens.json")
        for fg, bg in t["text_on_surface_pairs"]:
            ratio = contrast(t["color"][fg], t["color"][bg])
            self.assertGreaterEqual(ratio, 4.5, f"{fg} on {bg} = {ratio:.2f}")


if __name__ == "__main__":
    unittest.main()


class IndiaOnlyScopeTests(unittest.TestCase):
    def test_all_boards_are_indian(self):
        for b in load_json("data/registry/boards.json")["boards"]:
            self.assertEqual(b["country_id"], "in", b["id"])

    def test_only_planned_boards_besides_jkbose(self):
        for b in load_json("data/registry/boards.json")["boards"]:
            if b["id"] != "jkbose":
                self.assertEqual(b["status"], "planned")
