"""Runs the whole test suite and writes docs/TEST_REPORT.md from the REAL results.
Run:  python tools/make_test_report.py"""
import re, subprocess, sys, pathlib, datetime
R = pathlib.Path(__file__).resolve().parent.parent
p = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], cwd=R, capture_output=True, text=True)
out = p.stderr
rows = re.findall(r"^(test_\w+) \((\S+)\) \.\.\. (.+)$", out, re.M)
tot = re.search(r"Ran (\d+) tests", out).group(1)
skipped = [r for r in rows if r[2].startswith("skipped")]
fails = [r for r in rows if r[2] not in ("ok",) and not r[2].startswith("skipped")]
groups = {}
for n, c, res in rows:
    groups.setdefault(c.split(".")[0] + "." + c.split(".")[1], []).append(res)
lines = ["# Test report", "",
 f"Generated {datetime.date.today().isoformat()} by `tools/make_test_report.py` in the build sandbox (Python {sys.version.split()[0]}, Linux).",
 "", f"**Result: {tot} tests run, {len(fails)} failed, {len(skipped)} skipped.**" , "",
 "## Actually run in the sandbox", "", "| Test group | Tests | Passed |", "|---|---|---|"]
for g, rs in sorted(groups.items()):
    lines.append(f"| `{g}` | {len(rs)} | {sum(1 for x in rs if x == 'ok')} |")
lines += ["", "Also run: `python -m pipeline.validate_data` (registry, document records, public site data), `node --check` on every site script, and a smoke render of all pages and search/filter/calendar/school logic in Node (`tests/js_smoke.js`).",
 "", "What these cover: JSON schemas and registry rules; verification rules (OCR/uncertain/conflict records never VERIFIED OFFICIAL); metadata detection; duplicate and version detection; robots.txt logic; a complete pipeline run with FAKE downloads (no network); publish step; site pages, internal links, SEO tags, sitemap and robots.txt; search, filters, three-year paper slots, no-results message, school and calendar logic; WCAG AA colour contrast of the CSS colours; image alt text and file existence; page weight; Firebase rule structure (static review); workflow shape (daily at most, pull-request based).",
 ]
if skipped:
    lines += ["", "Skipped here: " + ", ".join(f"`{n}`" for n, _, _ in skipped)]
lines += ["", "## NOT run yet (must be done by you, on GitHub or a real phone)", "",
 "- GitHub Actions: `validate.yml`, `deploy-pages.yml`, `crawl.yml`, `check-sources.yml` have never run on GitHub.",
 "- Any real crawl: the 7 registry sources are unverified, all inactive. Scrapy and PyMuPDF were not installable in the sandbox (no network), so `crawler/` and the PyMuPDF branch of `pipeline/pdf_extract.py` are untested. Tesseract itself was exercised only if it is not listed as skipped above.",
 "- Real PDF extraction on real J&K documents (including OCR quality).",
 "- Firebase: the rules and `site/assets/js/feedback.js` have not been run against a live project or the emulator. Test in the Firebase console Rules Playground and submit one test review before launch.",
 "- Real-device checks: no browser was available, so layout, tap targets, the calendar and forms were checked only by code and static tests. Open the published site on your Android phone and report anything odd.",
 "- Broken external links: only internal links were checked. There are no real official document links yet.",
 "- AdSense, domain, canonical/sitemap URLs: `site_url` still contains `YOUR-USERNAME/YOUR-REPO`.",
 "", "## Not implemented (clearly)", "",
 "- Crawl4AI (optional JavaScript rendering): not added; add only if a checked source needs it.",
 "- Automatic collection of schools, scholarships and calendar items (official school search uses CAPTCHA; add by pull request).",
 "- A web admin panel (deliberate: use the GitHub app and Firebase console, see `docs/ADMIN_GUIDE.md`).",
 "- Live API or AI integration (see `docs/API_PLAN.md`).", ""]
(R / "docs/TEST_REPORT.md").write_text("\n".join(lines), encoding="utf-8")
print(f"{tot} run, {len(fails)} failed, {len(skipped)} skipped")
sys.exit(1 if fails else 0)
