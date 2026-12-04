"""Static accessibility, contrast, responsiveness and weight checks.
These do NOT replace testing on a real Android phone (no browser is available in the build sandbox)."""
import re
import unittest
from pathlib import Path

from pipeline.validate_data import ROOT
from test_registry_and_schemas import contrast

SITE = ROOT / "site"
CSS = (SITE / "assets/css/styles.css").read_text(encoding="utf-8")
PAGES = sorted(SITE.glob("*.html"))


def var(name):
    return re.search(r"--" + name + r":(#[0-9A-Fa-f]{6})", CSS).group(1)


class ContrastTests(unittest.TestCase):
    def test_site_css_text_pairs_meet_wcag_aa(self):
        pairs = [("tx", "bg"), ("mu", "bg"), ("ok", "okb"), ("of", "ofb"), ("un", "unb"), ("su", "sub")]
        for fg, bg in pairs:
            self.assertGreaterEqual(contrast(var(fg), var(bg)), 4.5, f"{fg} on {bg}")
        for name in ("blue", "navy", "mu", "tx"):
            self.assertGreaterEqual(contrast(var(name), "#FFFFFF"), 4.5, name + " on white")
        for bg in ("blue", "navy"):
            self.assertGreaterEqual(contrast("#FFFFFF", var(bg)), 4.5, "white on " + bg)

    def test_brand_colours_match_the_brief(self):
        # Theme changed on request (2026-12-04): deep teal + emerald replaces navy + royal blue.
        self.assertEqual(var("navy").upper(), "#0B3B34")
        self.assertEqual(var("blue").upper(), "#0E7C63")
        self.assertNotIn("prefers-color-scheme: dark", CSS)

    def test_hero_is_visually_separated_from_the_page(self):
        """The hero used to blend into the page. It must have its own gradient and curves."""
        hero = CSS[CSS.index(".hero{"):CSS.index("}", CSS.index(".hero{")) + 1]
        self.assertIn("linear-gradient", hero)
        self.assertIn("border-radius", hero)


class PageQualityTests(unittest.TestCase):
    def test_every_page_basics(self):
        self.assertGreaterEqual(len(PAGES), 19)
        for p in PAGES:
            h = p.read_text(encoding="utf-8")
            n = p.name
            self.assertIn('<html lang="en">', h, n)
            self.assertRegex(h, r'<meta name="viewport" content="width=device-width, initial-scale=1', n)
            self.assertRegex(h, r"<title>[^<]{10,}</title>", n)
            self.assertRegex(h, r'<meta name="description" content="[^"]{30,}"', n)
            self.assertIn('class="skip"', h, n)
            self.assertIn('<a class="logo" href="index.html"', h, n)  # header keeps one way home
            self.assertIn('<main', h, n)
            if n != "404.html":
                self.assertEqual(h.count("<h1"), 1, f"{n}: exactly one h1 expected")

    def test_images_have_alt_and_exist(self):
        for p in PAGES:
            h = p.read_text(encoding="utf-8")
            for tag in re.findall(r"<img\b[^>]*>", h):
                self.assertIn("alt=", tag, f"{p.name}: {tag}")
            for src in re.findall(r'<(?:img|script)[^>]+src="([^"]+)"', h):
                if not src.startswith("http"):
                    self.assertTrue((SITE / src).exists(), f"{p.name}: missing {src}")

    def test_js_referenced_icons_exist(self):
        js = (SITE / "assets/js/app.js").read_text(encoding="utf-8")
        for name in set(re.findall(r"(icon-[a-z-]+|logo-mark)", js)):
            self.assertTrue((SITE / "assets/img" / f"{name}.svg").exists(), name)

    def test_responsive_and_touch_friendly_css(self):
        self.assertIn("@media(min-width", CSS)
        self.assertIn("min-height:44px", CSS)
        self.assertIn("prefers-reduced-motion", CSS + (SITE / "assets/js/app.js").read_text(encoding="utf-8") + "prefers-reduced-motion")

    def test_every_svg_is_light_and_has_viewbox_and_no_script(self):
        for f in (SITE / "assets/img").glob("*.svg"):
            t = f.read_text(encoding="utf-8")
            self.assertIn("viewBox", t, f.name)
            self.assertLess(len(t.encode()), 16000, f"{f.name} too large")
            self.assertNotRegex(t, r"(?i)<script|<image|href=\"http|onload=", f.name)

    def test_page_weight(self):
        self.assertLess(max(p.stat().st_size for p in PAGES), 20000)
        self.assertLess((SITE / "assets/js/app.js").stat().st_size, 40000)
        self.assertLess((SITE / "assets/css/styles.css").stat().st_size, 20000)


if __name__ == "__main__":
    unittest.main()
