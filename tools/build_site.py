"""Checks that the static site in /site is present and complete.

The pages in /site are maintained directly (single-page-per-file design with the
CSS and JS inlined), so this script no longer generates them. It only verifies
that every page a visitor can reach exists, and fails the build if one is
missing. Run:  python tools/build_site.py
"""
import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"

PAGES = ["index", "syllabus", "papers", "results", "date-sheets", "notifications",
         "calendar", "schools", "scholarships", "library", "search", "about", "guides",
         "verification", "privacy", "terms", "contact", "report", "contribute", "404"]
ASSETS = ["assets/img/logo-mark.svg", "assets/img/logo-full.svg", "assets/img/hero.svg",
          "data/documents.json", "data/schools.json", "data/calendar.json", "data/demo.json",
          "sitemap.xml", "robots.txt"]

missing = [f"{p}.html" for p in PAGES if not (SITE / f"{p}.html").exists()]
missing += [a for a in ASSETS if not (SITE / a).exists()]
if missing:
    print("Missing site files: " + ", ".join(missing))
    sys.exit(1)
print(f"site OK: {len(PAGES)} pages, {len(ASSETS)} required assets")
