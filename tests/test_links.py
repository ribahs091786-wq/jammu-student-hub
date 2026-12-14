"""Site-wide checks on the generated output in /site.

Covers internal links, assets, SEO files and the mobile viewport declaration.
It does not render pages, so it cannot judge visual layout - only structure.
Run `python tools/build_site.py` first.
"""
import pathlib
import re
import unittest
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"


class _Refs(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs = []
        self.metas = []
        self.links = []
        self.titles = []
        self.h1 = 0
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("a", "link") and a.get("href"):
            self.refs.append(a["href"])
        if tag in ("img", "script") and a.get("src"):
            self.refs.append(a["src"])
        if tag == "meta":
            self.metas.append(a)
        if tag == "link":
            self.links.append(a)
        if tag == "title":
            self._in_title = True
        if tag == "h1":
            self.h1 += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.titles.append(data.strip())


def pages():
    return sorted(p for p in SITE.glob("*.html"))


def parse(path):
    p = _Refs()
    p.feed(path.read_text(encoding="utf-8"))
    return p


SKIP_PREFIXES = ("http://", "https://", "mailto:", "tel:", "javascript:", "data:", "#")


class LinkTests(unittest.TestCase):
    def test_built_site_exists(self):
        self.assertTrue(pages(), "no pages in site/ - run tools/build_site.py")

    def test_every_internal_link_and_asset_resolves(self):
        broken = []
        for page in pages():
            for ref in parse(page).refs:
                if ref.startswith(SKIP_PREFIXES) or not ref:
                    continue
                target = (page.parent / ref.split("#")[0].split("?")[0]).resolve()
                if not target.exists():
                    broken.append(f"{page.name} -> {ref}")
        self.assertEqual(broken, [], "broken internal references:\n" + "\n".join(broken))

    def test_no_placeholder_urls_in_output(self):
        bad = []
        for page in pages():
            text = page.read_text(encoding="utf-8")
            for token in ("YOUR-USERNAME", "YOUR-REPO", "http://localhost"):
                if token in text:
                    bad.append(f"{page.name}: {token}")
        self.assertEqual(bad, [], "\n".join(bad))

    def test_canonical_urls_point_at_the_live_site(self):
        for page in pages():
            if page.name == "404.html":
                continue
            text = page.read_text(encoding="utf-8")
            self.assertIn("https://ribahs091786-wq.github.io/jammu-student-hub/", text, page.name)


class HomePageTests(unittest.TestCase):
    """The home page is now the only navigation hub, so it must link everywhere."""

    def test_home_links_to_every_section(self):
        refs = parse(SITE / "index.html").refs
        for target in ("syllabus.html", "papers.html", "results.html", "date-sheets.html",
                       "notifications.html", "calendar.html", "schools.html", "scholarships.html",
                       "library.html", "search.html"):
            self.assertIn(target, refs, f"home page does not link to {target}")

    def test_demo_banner_is_labelled(self):
        """Demo records are on, so every page must say so in plain words."""
        for page in pages():
            t = page.read_text(encoding="utf-8")
            if "DEMO DATA ON" in t:
                self.assertIn("not real government data", t, page.name)

    def test_top_navigation_menu_present(self):
        for page in pages():
            if page.name == "404.html":
                continue
            self.assertIn('aria-label="Main"', page.read_text(encoding="utf-8"), page.name)

    def test_every_page_has_a_way_back_home(self):
        for page in pages():
            if page.name in ("index.html", "404.html"):
                continue
            self.assertIn("index.html", parse(page).refs, f"{page.name}: no link back home")


class SeoTests(unittest.TestCase):
    def test_titles_and_descriptions(self):
        for page in pages():
            p = parse(page)
            title = "".join(p.titles).strip()
            self.assertTrue(title, f"{page.name}: empty title")
            self.assertIn("Jammu Student Hub", title, f"{page.name}: title lacks the site name")
            desc = next((m.get("content", "") for m in p.metas if m.get("name") == "description"), "")
            self.assertGreater(len(desc), 40, f"{page.name}: description too short")

    def test_one_h1_per_page(self):
        for page in pages():
            self.assertEqual(parse(page).h1, 1, f"{page.name}: should have exactly one h1")

    def test_viewport_for_mobile(self):
        for page in pages():
            p = parse(page)
            vp = next((m.get("content", "") for m in p.metas if m.get("name") == "viewport"), "")
            self.assertIn("width=device-width", vp, f"{page.name}: no mobile viewport")

    def test_stylesheet_and_icon_present(self):
        for page in pages():
            hrefs = [l.get("href", "") for l in parse(page).links]
            html = page.read_text(encoding="utf-8")
            has_css = any(h.split("?")[0].endswith("styles.css") for h in hrefs) or "<style>" in html
            self.assertTrue(has_css, f"{page.name}: stylesheet missing")
            self.assertTrue(any("logo-mark.svg" in h for h in hrefs), f"{page.name}: favicon missing")

    def test_sitemap_lists_real_pages(self):
        sm = (SITE / "sitemap.xml").read_text(encoding="utf-8")
        locs = re.findall(r"<loc>([^<]+)</loc>", sm)
        self.assertTrue(locs, "sitemap is empty")
        for loc in locs:
            rel = loc.split("/jammu-student-hub/")[-1].split("?")[0]
            target = SITE / ("index.html" if rel in ("", "jammu-student-hub/") else rel)
            self.assertTrue(target.exists(), f"sitemap points at a missing file: {loc}")

    def test_admin_page_kept_out_of_search(self):
        sm = (SITE / "sitemap.xml").read_text(encoding="utf-8")
        self.assertNotIn("admin.html", sm)
        if not (SITE / "admin.html").exists():
            return
        self.assertIn('content="noindex', (SITE / "admin.html").read_text(encoding="utf-8"))

    def test_robots_has_sitemap(self):
        robots = (SITE / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("Sitemap:", robots)
        self.assertIn("sitemap.xml", robots)


class AssetTests(unittest.TestCase):
    def test_expected_assets_exist(self):
        for name in ("assets/img/logo-full.svg", "assets/img/logo-mark.svg",
                     "assets/img/og-share.png", "assets/img/hero.svg",
                     "data/demo.json", "data/documents.json", "sitemap.xml", "robots.txt"):
            self.assertTrue((SITE / name).exists(), f"missing asset: {name}")

    def test_css_is_not_empty(self):
        css = (SITE / "assets" / "css" / "styles.css")
        if css.exists():
            self.assertGreater(len(css.read_text(encoding="utf-8")), 2000)
            return
        # this build carries its CSS inline in every page
        for page in pages():
            m = re.search(r"<style[^>]*>(.*?)</style>", page.read_text(encoding="utf-8"), re.S)
            self.assertTrue(m and len(m.group(1)) > 2000, f"{page.name}: no inline stylesheet")

    def test_no_script_references_a_missing_file(self):
        for page in pages():
            for ref in parse(page).refs:
                if ref.endswith(".js") and not ref.startswith(SKIP_PREFIXES):
                    self.assertTrue((page.parent / ref).exists(), f"{page.name}: missing script {ref}")


if __name__ == "__main__":
    unittest.main()
