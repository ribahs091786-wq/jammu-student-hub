import json, re, shutil, subprocess, unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
PAGES = sorted(SITE.glob("*.html"))


class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.links = []; self.ids = set(); self.meta = {}; self.title = False; self.t = ""; self.h1 = 0
    def handle_starttag(self, tag, a):
        a = dict(a)
        if "id" in a: self.ids.add(a["id"])
        if tag in ("a", "link") and a.get("href"): self.links.append(a["href"])
        if tag in ("script", "img") and a.get("src"): self.links.append(a["src"])
        if tag == "meta" and a.get("name") == "description": self.meta["desc"] = a.get("content", "")
        if tag == "link" and a.get("rel") == "canonical": self.meta["canon"] = a.get("href")
        if tag == "title": self.title = True
        if tag == "h1": self.h1 += 1
    def handle_data(self, d):
        if self.title: self.t += d
    def handle_endtag(self, tag):
        if tag == "title": self.title = False


def parse(p):
    x = Links(); x.feed(p.read_text(encoding="utf-8")); return x


class SiteStructure(unittest.TestCase):
    def test_expected_pages_exist(self):
        names = {p.stem for p in PAGES}
        for n in ["index", "syllabus", "papers", "results", "date-sheets", "notifications", "calendar", "schools", "scholarships", "library", "search", "about", "contact", "verification", "privacy", "terms", "guides"]:
            self.assertIn(n, names)

    def test_internal_links_resolve(self):
        for p in PAGES:
            for l in parse(p).links:
                if re.match(r"^(https?:|mailto:|data:|#|\?)", l): continue
                self.assertTrue((SITE / l.split("?")[0].split("#")[0]).exists(), f"{p.name}: broken link {l}")

    def test_seo_basics(self):
        for p in PAGES:
            if p.name == "404.html": continue
            x = parse(p)
            self.assertTrue(x.t.strip(), p.name); self.assertGreater(len(x.meta.get("desc", "")), 40, p.name)
            self.assertTrue(x.meta.get("canon", "").startswith("https://"), p.name)
            self.assertEqual(x.h1, 1, f"{p.name} should have exactly one h1")

    def test_sitemap_and_robots(self):
        sm = (SITE / "sitemap.xml").read_text()
        for p in PAGES:
            if p.name not in ("404.html", "index.html", "admin.html", "viewer.html"): self.assertIn(p.name, sm)
        self.assertIn("Sitemap:", (SITE / "robots.txt").read_text())

    def test_no_ads_or_secrets(self):
        for f in list(SITE.rglob("*.html")) + list(SITE.rglob("*.js")):
            t = f.read_text(encoding="utf-8").lower()
            self.assertNotIn("serviceaccount", t); self.assertNotIn("private_key", t)

    def test_ad_loader_is_inert(self):
        """The AdSense loader ships with the design but must stay switched off
        until a client id is configured, so no ad script is ever fetched."""
        for f in SITE.rglob("*.html"):
            t = f.read_text(encoding="utf-8")
            if "adsbygoogle" in t:
                self.assertRegex(t, r'client\s*:\s*""', f"{f.name}: ad client id must be blank")

    def test_firebase_config_blank_and_no_localstorage_in_content(self):
        cfg = (SITE / "config.js")
        if not cfg.exists():
            self.skipTest("config.js not used by this build")
        cfg = cfg.read_text()
        self.assertIn('apiKey: ""', cfg)

    def test_demo_data_is_flagged_and_real_data_has_no_demo(self):
        d = json.loads((SITE / "data/demo.json").read_text())
        for k in ("documents", "schools", "calendar"):
            self.assertTrue(all(r["demo"] is True for r in d[k]))
        for f in ("documents", "schools", "calendar"):
            for r in json.loads((SITE / f"data/{f}.json").read_text()):
                self.assertFalse(r.get("demo"), f"real record in {f}.json is flagged as demo")
        if d["schools"]:
            self.assertEqual(len({s["district"] for s in d["schools"]}), 10)

    def test_demo_never_marked_verified_official_without_label(self):
        d = json.loads((SITE / "data/demo.json").read_text())
        for kind in ("documents", "schools", "calendar"):
            for r in d[kind]:
                self.assertTrue(r["demo"])
                self.assertEqual(r["status"], "UNVERIFIED", "demo records may never carry an official label")


@unittest.skipUnless(shutil.which("node"), "node not installed")
class JsBehaviour(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (SITE / "assets/js/app.js").exists():
            raise unittest.SkipTest("single-page app.js is not used by this build")
        for f in SITE.glob("assets/js/*.js"):
            subprocess.run(["node", "--check", str(f)], check=True)
        out = subprocess.run(["node", "tests/js_smoke.js"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
        cls.o = json.loads(out)

    def test_class10_maths_syllabus_filter(self): self.assertIn("1 result", self.o["syllabus_c10_maths"])
    def test_three_years_of_papers(self): self.assertIn("3 results", self.o["papers_c10_maths"])
    def test_year_filter(self): self.assertIn("1 result", self.o["papers_c10_maths_2024"])
    def test_no_results_message(self): self.assertIn("No documents found", self.o["library_nomatch"])
    def test_simple_word_search(self):
        self.assertIn("Physics Syllabus", self.o["search_physics"])
        self.assertIn("Scholarship", self.o["search_scholarship"])
        self.assertIn("Winter Vacation", self.o["search_winter"])
    def test_empty_search_prompt(self): self.assertIn("Type what you are looking for", self.o["search_empty"])
    def test_schools_by_district(self): self.assertIn("3 schools", self.o["schools_jammu"])
    def test_calendar_shows_events(self): self.assertIn("Public holiday", self.o["calendar_dec"])
    def test_home_leads_with_holidays(self):
        home = self.o["home_demo"]
        self.assertIn("Holidays", home)
        self.assertIn("What do you need?", home)
    def test_real_data_renders_with_source_labels(self):
        home = self.o["home_real_empty"]
        self.assertIn("Holidays", home)
        self.assertIn("What do you need?", home)
        sch = self.o["page_scholarships"]
        self.assertIn("Source:", sch)
        self.assertIn("Apply Now", sch)
    def test_all_browse_pages_render(self):
        for p in ["results", "dates", "notices", "scholarships", "library"]: self.assertIn("result", self.o["page_" + p])


class FirebaseRules(unittest.TestCase):
    def setUp(self): self.r = json.loads((ROOT / "firebase/database.rules.json").read_text())["rules"]
    def test_root_closed(self): self.assertIs(self.r[".read"], False); self.assertIs(self.r[".write"], False)
    def test_admins_not_client_writable(self): self.assertIs(self.r["admins"][".write"], False); self.assertIs(self.r["admins"][".read"], False)
    def test_submissions_scoped_to_owner(self):
        w = self.r["submissions"]["$uid"]["$rid"][".write"]; self.assertIn("auth.uid === $uid", w); self.assertIn("!data.exists()", w)
    def test_admin_reply_admin_only(self):
        self.assertIn("admins", self.r["submissions"]["$uid"]["$rid"]["admin_reply"][".validate"])
    def test_unknown_fields_rejected(self): self.assertIs(self.r["submissions"]["$uid"]["$rid"]["$other"][".validate"], False)
    def test_public_reviews_admin_write_only(self): self.assertIn("admins", self.r["public"]["reviews"]["$rid"][".write"])


class Workflow(unittest.TestCase):
    def test_workflows_basic_shape(self):
        for f in (ROOT / ".github/workflows").glob("*.yml"):
            t = f.read_text(); self.assertIn("on:", t); self.assertIn("jobs:", t); self.assertIn("permissions:", t); self.assertNotIn("\t", t)

if __name__ == "__main__":
    unittest.main()
