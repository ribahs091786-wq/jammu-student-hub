import copy
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from pipeline import classify as C, dedupe as D, verify as V, robots as R, pdf_extract as P
from pipeline import run_pipeline as RP, publish_data as PD, check_sources as CS
from pipeline.validate_data import ROOT, check_verification_rules, load_json, validate_schema

SRC = {"id": "jkbose-main", "name": "JKBOSE official website", "base_url": "https://jkbose.example.gov.in/", "board_id": "jkbose",
       "region_ids": ["jammu-division", "kashmir-division"], "trust_level": "official_primary", "organisation": "x",
       "categories": [], "crawl_method": "scrapy", "active": True,
       "checks": {"accessibility_checked": True, "robots_checked": True, "terms_checked": True, "last_check_date": "2000-01-01"}}
PDF = {"ok": True, "content": b"%PDF-1.4 fixture-A", "content_type": "application/pdf"}
TXT = lambda method="pdf_text": (lambda data: {"ok": True, "method": method, "machine_extracted": True, "text": "Class 10 Mathematics 2024-25"})
ITEM = {"source_id": "jkbose-main", "url": "https://jkbose.example.gov.in/files/maths-syllabus.pdf", "title": "Class 10 Mathematics Syllabus 2024-25"}
DOC_SCHEMA = load_json("schemas/document.schema.json")


def process(item=ITEM, fetched=PDF, existing=(), extract=None, src=SRC):
    return RP.process_item(item, fetched, src, list(existing), "2000-01-01", extract or TXT())


class ClassifyTests(unittest.TestCase):
    def test_class_variants(self):
        self.assertEqual(C.detect_class("Syllabus Class 10"), 10)
        self.assertEqual(C.detect_class("12th Physics paper"), 12)
        self.assertEqual(C.detect_class("Class XII notice"), 12)
        self.assertEqual(C.detect_class("Class 9 and Class 10 date sheet"), None)
        self.assertIsNone(C.detect_class("Class 5 syllabus"))
        self.assertIsNone(C.detect_class("Academic session 2024-25"))

    def test_subject_social_science_is_not_science(self):
        self.assertEqual(C.detect_subject("Social Science paper"), "Social Science")
        self.assertEqual(C.detect_subject("Science paper"), "Science")
        self.assertIsNone(C.detect_subject("Physics and Chemistry"))
        self.assertEqual(C.detect_subject("Maths syllabus"), "Mathematics")

    def test_academic_year(self):
        self.assertEqual(C.detect_academic_year("Session 2024-25"), "2024-25")
        self.assertEqual(C.detect_academic_year("Session 2024-2025"), "2024-25")
        self.assertIsNone(C.detect_academic_year("Session 2024-27"))
        self.assertIsNone(C.detect_academic_year("2023-24 and 2024-25"))

    def test_dates(self):
        self.assertEqual(C.detect_dates("Dated 05/03/2025"), ["2025-03-05"])
        self.assertEqual(C.detect_dates("on 5 March 2025"), ["2025-03-05"])
        self.assertEqual(C.detect_dates("31/02/2025"), [])
        self.assertIsNone(C.detect_publication_date("05/03/2025 and 06/03/2025"))

    def test_document_types(self):
        self.assertEqual(C.detect_document_type("Class 10 Date Sheet"), ("date_sheet", "high"))
        self.assertEqual(C.detect_document_type("Class 10 Result Notice"), ("result", "high"))
        self.assertEqual(C.detect_document_type("Winter vacation circular")[0], "holiday_calendar")
        self.assertEqual(C.detect_document_type("Random file"), ("other_official", "low"))

    def test_classify_confidence(self):
        self.assertEqual(C.classify("Class 10 Mathematics Syllabus 2024-25")["metadata_confidence"], "high")
        self.assertEqual(C.classify("Mathematics Syllabus")["metadata_confidence"], "medium")
        self.assertEqual(C.classify("scan0001.pdf")["metadata_confidence"], "low")


class DedupeTests(unittest.TestCase):
    def test_normalize_url(self):
        self.assertEqual(D.normalize_url("HTTPS://Site.GOV.in/a/b/?utm_source=x&id=2#top"), "https://site.gov.in/a/b?id=2")

    def test_same_file_at_other_url_is_duplicate(self):
        rec = process()["record"]
        kind, _ = D.find_duplicate("https://mirror.example/other.pdf", rec["sha256"], [rec])
        self.assertEqual(kind, "same_file")

    def test_changed_content_same_url_is_new_version(self):
        rec = process()["record"]
        kind, _ = D.find_duplicate(rec["original_url"], "b" * 64, [rec])
        self.assertEqual(kind, "same_url_changed")

    def test_copies_count_as_one_confirmation(self):
        a = process()["record"]
        b = copy.deepcopy(a); b["id"] = "other-copy-record"
        self.assertEqual(D.independent_confirmations([a, b]), 1)


class VerifyAndRobotsTests(unittest.TestCase):
    def test_status_rules(self):
        s = V.assign_status
        self.assertEqual(s("official_primary", True, "pdf_text", "high", [], "pending")[0], "VERIFIED_OFFICIAL")
        self.assertEqual(s("official_primary", True, "ocr", "high", [], "pending")[0], "OFFICIAL_NOT_FULLY_VERIFIED")
        self.assertEqual(s("official_primary", True, "pdf_text", "medium", [], "pending")[0], "OFFICIAL_NOT_FULLY_VERIFIED")
        self.assertEqual(s("official_primary", True, "ocr", "high", [], "approved")[0], "VERIFIED_OFFICIAL")
        self.assertEqual(s("official_primary", True, "pdf_text", "high", ["date mismatch"], "approved")[0], "OFFICIAL_NOT_FULLY_VERIFIED")
        self.assertEqual(s("supplementary", True, "pdf_text", "high", [], "pending")[0], "SUPPLEMENTARY")
        self.assertEqual(s("official_primary", False, "none", "low", [], "pending")[0], "SOURCE_UNAVAILABLE")
        self.assertEqual(s("mystery", True, "pdf_text", "high", [], "pending")[0], "UNVERIFIED")

    def test_robots(self):
        txt = "User-agent: *\nDisallow: /private/\n"
        self.assertTrue(R.is_allowed(txt, "https://x.gov.in/docs/a.pdf"))
        self.assertFalse(R.is_allowed(txt, "https://x.gov.in/private/a.pdf"))
        self.assertTrue(R.may_crawl("missing", "", "https://x.gov.in/"))
        self.assertFalse(R.may_crawl("error", "", "https://x.gov.in/"), "unreadable robots.txt must block crawling")
        self.assertFalse(R.may_crawl("ok", "User-agent: *\nDisallow: /\n", "https://x.gov.in/a"))

    def test_pdf_helpers(self):
        self.assertTrue(P.needs_ocr("  ", 3))
        self.assertFalse(P.needs_ocr("x" * 500, 3))
        res = P.extract_pdf("/nonexistent.pdf")
        self.assertFalse(res["ok"])


class ProcessItemTests(unittest.TestCase):
    def test_new_official_record_is_schema_valid(self):
        res = process()
        rec = res["record"]
        self.assertEqual(res["action"], "new")
        self.assertEqual(validate_schema(rec, DOC_SCHEMA), [])
        self.assertEqual(check_verification_rules(rec), [])
        self.assertEqual(rec["verification"]["status"], "VERIFIED_OFFICIAL")
        self.assertEqual((rec["class"], rec["subject"], rec["academic_year"]), (10, "Mathematics", "2024-25"))

    def test_ocr_record_is_never_verified_and_goes_to_review(self):
        res = process(extract=TXT("ocr"))
        rec = res["record"]
        self.assertEqual(rec["verification"]["status"], "OFFICIAL_NOT_FULLY_VERIFIED")
        self.assertEqual(rec["review"]["state"], "pending")
        self.assertTrue(res["needs_review"])
        self.assertTrue(rec["extraction"]["machine_extracted"])
        self.assertEqual(check_verification_rules(rec), [])

    def test_unreadable_pdf_text_is_not_auto_verified_when_title_is_vague(self):
        res = process(item={**ITEM, "title": "scan0001.pdf"}, extract=lambda d: {"ok": False, "method": "none", "text": "", "machine_extracted": False})
        self.assertNotEqual(res["record"]["verification"]["status"], "VERIFIED_OFFICIAL")

    def test_duplicate_is_skipped(self):
        first = process()["record"]
        res = process(existing=[first])
        self.assertEqual(res["action"], "skip_duplicate")
        self.assertEqual(res["record"]["id"], first["id"])

    def test_changed_file_supersedes_old_and_keeps_it(self):
        old = process()["record"]
        res = process(fetched={**PDF, "content": b"%PDF-1.4 fixture-B"}, existing=[old])
        self.assertEqual(res["action"], "new_version")
        self.assertEqual(res["superseded"]["verification"]["status"], "SUPERSEDED")
        self.assertEqual(res["superseded"]["version"]["superseded_by"], res["record"]["id"])
        self.assertEqual(res["record"]["version"], {"number": 2, "supersedes": old["id"], "superseded_by": None})
        for r in (res["record"], res["superseded"]):
            self.assertEqual(validate_schema(r, DOC_SCHEMA), [])
            self.assertEqual(check_verification_rules(r), [])

    def test_failed_fetch_marks_source_unavailable_without_pretending(self):
        old = process()["record"]
        res = process(fetched={"ok": False, "error": "HTTP 503"}, existing=[old])
        self.assertEqual(res["action"], "unavailable")
        self.assertEqual(res["record"]["verification"]["status"], "SOURCE_UNAVAILABLE")
        self.assertIsNone(process(fetched={"ok": False, "error": "x"})["record"])

    def test_supplementary_source_never_official(self):
        res = process(src={**SRC, "trust_level": "supplementary"})
        self.assertEqual(res["record"]["verification"]["status"], "SUPPLEMENTARY")
        self.assertEqual(check_verification_rules(res["record"]), [])

    def test_domain_allowlist(self):
        self.assertTrue(RP.is_official_domain("https://jkbose.example.gov.in/a.pdf", SRC))
        self.assertTrue(RP.is_official_domain("https://other.nic.in/a.pdf", SRC))
        self.assertFalse(RP.is_official_domain("https://random-blog.com/a.pdf", SRC))
        self.assertFalse(RP.is_official_domain("https://other.nic.in/a.pdf", {**SRC, "trust_level": "supplementary"}))


class EndToEndTests(unittest.TestCase):
    """Runs the whole pipeline in a temp copy of the repo with FAKE fetch/robots (no network)."""
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        for d in ("data/registry", "config"):
            shutil.copytree(ROOT / d, self.tmp / d)
        (self.tmp / "data/logs/crawl").mkdir(parents=True)
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def activate(self):
        p = self.tmp / "data/registry/sources.json"
        d = json.loads(p.read_text())
        s = d["sources"][0]
        s.update(active=True, crawl_method="scrapy", base_url="https://jkbose.example.gov.in/",
                 checks={"accessibility_checked": True, "robots_checked": True, "terms_checked": True, "last_check_date": "2000-01-01"})
        p.write_text(json.dumps(d))
        return s["id"]

    def run_it(self, items, robots=("missing", ""), fetch=None):
        (self.tmp / "data/logs/crawl/discovered.jsonl").write_text("\n".join(json.dumps(i) for i in items))
        return RP.run(self.tmp, fetch_fn=fetch or (lambda u: dict(PDF, content=u.encode())), extract_fn=TXT(),
                      robots_fn=lambda base: robots, sleep=lambda s: None, today="2000-01-01")

    def test_no_active_sources_fetches_nothing(self):
        called = []
        s = RP.run(self.tmp, fetch_fn=lambda u: called.append(u), today="2000-01-01")
        self.assertEqual(called, [])
        self.assertIn("No active sources", s["note"])
        self.assertEqual(list((self.tmp / "data/documents/current").rglob("*.json")), [])

    def test_full_flow(self):
        sid = self.activate()
        items = [{"source_id": sid, "url": "https://jkbose.example.gov.in/a.pdf", "title": "Class 10 Mathematics Syllabus 2024-25"},
                 {"source_id": sid, "url": "https://jkbose.example.gov.in/b.pdf", "title": "scan0002.pdf"},
                 {"source_id": sid, "url": "https://evil-blog.com/c.pdf", "title": "Class 10 Result"}]
        s = self.run_it(items)
        self.assertEqual((s["new"], s["skipped_non_official"]), (2, 1))
        self.assertGreaterEqual(s["review_queue_size"], 1)
        recs = RP.load_current(self.tmp)
        for r in recs:
            self.assertEqual(validate_schema(r, DOC_SCHEMA), [])
            self.assertEqual(check_verification_rules(r), [])
        again = self.run_it(items)
        self.assertEqual((again["new"], again["duplicates"]), (0, 2))
        n, held = PD.publish(self.tmp)
        site = json.loads((self.tmp / "site/data/documents.json").read_text())
        self.assertEqual(n, len(site))
        self.assertEqual(held, s["review_queue_size"])
        self.assertTrue(all(not r["demo"] for r in site))
        self.assertEqual(site[0]["type"], "syllabus")
        self.assertFalse({r["id"] for r in site} & {i["id"] for i in json.loads((self.tmp / "data/review/queue.json").read_text())["items"]})

    def test_robots_block_stops_fetching(self):
        sid = self.activate()
        called = []
        s = self.run_it([{"source_id": sid, "url": "https://jkbose.example.gov.in/a.pdf", "title": "Class 10 Result"}],
                        robots=("ok", "User-agent: *\nDisallow: /\n"), fetch=lambda u: called.append(u))
        self.assertEqual((s["blocked_by_robots"], called), (1, []))

    def test_unreadable_robots_blocks(self):
        sid = self.activate()
        s = self.run_it([{"source_id": sid, "url": "https://jkbose.example.gov.in/a.pdf", "title": "x y z"}], robots=("error", ""))
        self.assertEqual(s["blocked_by_robots"], 1)

    def test_check_sources_report_never_activates(self):
        rep = CS.build_report(load_json("data/registry/sources.json")["sources"], robots_fn=lambda b: ("ok", "User-agent: *\nDisallow:\n"),
                              home_fn=lambda u: {"reachable": True, "http_status": 200}, now="2000-01-01T00:00:00+00:00")
        self.assertEqual(len(rep["results"]), 7)
        self.assertTrue(all("NOT CHECKED" in r["terms_of_use"] for r in rep["results"]))
        self.assertTrue(all(not s["active"] for s in load_json("data/registry/sources.json")["sources"]))


class RepoStateTests(unittest.TestCase):
    def test_no_fake_records_in_real_data_dirs(self):
        for f in (ROOT / "data/documents/current").rglob("*.json"):
            for r in json.loads(f.read_text()):
                self.assertNotIn("demo", r["id"])

    def test_crawler_is_polite_and_cannot_submit_forms(self):
        st = (ROOT / "crawler/jsh_crawler/settings.py").read_text()
        sp = (ROOT / "crawler/jsh_crawler/spiders/registry.py").read_text()
        self.assertIn("ROBOTSTXT_OBEY = True", st)
        self.assertRegex(st, r"DOWNLOAD_DELAY = [1-9]")
        self.assertNotIn("FormRequest", sp)
        self.assertNotIn("from_response", sp)

    def test_python_files_compile(self):
        for f in list((ROOT / "pipeline").glob("*.py")) + list((ROOT / "crawler").rglob("*.py")) + list((ROOT / "tools").glob("*.py")):
            compile(f.read_text(encoding="utf-8"), str(f), "exec")

    def test_js_syntax(self):
        if not shutil.which("node"):
            self.skipTest("node not installed")
        for f in (ROOT / "site/assets/js").glob("*.js"):
            r = subprocess.run(["node", "--check", str(f)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, f"{f.name}: {r.stderr}")

    def test_community_files_exist(self):
        for f in ("README.md", "LICENSE", "CONTRIBUTING.md", "CODE_OF_CONDUCT.md", "SECURITY.md", ".github/PULL_REQUEST_TEMPLATE.md",
                  ".github/ISSUE_TEMPLATE/report_mistake.yml", ".github/ISSUE_TEMPLATE/suggest_source.yml", "docs/API_PLAN.md",
                  "docs/ADMIN_GUIDE.md", "docs/DEPLOY_ANDROID.md", "docs/ASSET_INVENTORY.md", "docs/TEST_REPORT.md"):
            self.assertGreater((ROOT / f).stat().st_size, 200, f)

    def test_crawl_workflow_is_conservative(self):
        wf = (ROOT / ".github/workflows/crawl.yml").read_text()
        cron = re.search(r'cron:\s*"([^"]+)"', wf).group(1).split()
        self.assertTrue(cron[0].isdigit() and cron[1].isdigit() and cron[2:] == ["*", "*", "*"], "must run at most once per day")
        self.assertIn("workflow_dispatch", wf)
        self.assertIn("pull-requests: write", wf)
        self.assertNotIn("git push origin main", wf, "data changes must go through a pull request")

    def test_tesseract_cli_reads_text_if_available(self):
        if not (shutil.which("tesseract") and shutil.which("convert")):
            self.skipTest("tesseract/imagemagick not installed")
        with tempfile.TemporaryDirectory() as d:
            png = str(Path(d) / "t.png")
            r = subprocess.run(["convert", "-size", "700x160", "xc:white", "-fill", "black", "-pointsize", "64",
                                "-annotate", "+20+100", "Class Ten Maths", png], capture_output=True)
            if r.returncode != 0:
                self.skipTest("imagemagick cannot draw text here")
            self.assertIn("maths", P.ocr_image(png).lower())


if __name__ == "__main__":
    unittest.main()
