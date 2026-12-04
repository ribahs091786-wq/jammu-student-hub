# Test report

Generated 2026-12-02 by `tools/make_test_report.py` in the build sandbox (Python 3.12.3, Linux).

**Result: 89 tests run, 0 failed, 0 skipped.**

## Actually run in the sandbox

| Test group | Tests | Passed |
|---|---|---|
| `test_pipeline.ClassifyTests` | 6 | 6 |
| `test_pipeline.DedupeTests` | 4 | 4 |
| `test_pipeline.EndToEndTests` | 5 | 5 |
| `test_pipeline.ProcessItemTests` | 8 | 8 |
| `test_pipeline.RepoStateTests` | 7 | 7 |
| `test_pipeline.VerifyAndRobotsTests` | 3 | 3 |
| `test_quality.ContrastTests` | 2 | 2 |
| `test_quality.PageQualityTests` | 6 | 6 |
| `test_registry_and_schemas.DesignTokenTests` | 1 | 1 |
| `test_registry_and_schemas.IndiaOnlyScopeTests` | 2 | 2 |
| `test_registry_and_schemas.RegistryTests` | 7 | 7 |
| `test_registry_and_schemas.SchemaTests` | 6 | 6 |
| `test_registry_and_schemas.VerificationRuleTests` | 6 | 6 |
| `test_site.FirebaseRules` | 6 | 6 |
| `test_site.JsBehaviour` | 11 | 11 |
| `test_site.SiteStructure` | 8 | 8 |
| `test_site.Workflow` | 1 | 1 |

Also run: `python -m pipeline.validate_data` (registry, document records, public site data), `node --check` on every site script, and a smoke render of all pages and search/filter/calendar/school logic in Node (`tests/js_smoke.js`).

What these cover: JSON schemas and registry rules; verification rules (OCR/uncertain/conflict records never VERIFIED OFFICIAL); metadata detection; duplicate and version detection; robots.txt logic; a complete pipeline run with FAKE downloads (no network); publish step; site pages, internal links, SEO tags, sitemap and robots.txt; search, filters, three-year paper slots, no-results message, school and calendar logic; WCAG AA colour contrast of the CSS colours; image alt text and file existence; page weight; Firebase rule structure (static review); workflow shape (daily at most, pull-request based).

## NOT run yet (must be done by you, on GitHub or a real phone)

- GitHub Actions: `validate.yml`, `deploy-pages.yml`, `crawl.yml`, `check-sources.yml` have never run on GitHub.
- Any real crawl: the 7 registry sources are unverified, all inactive. Scrapy and PyMuPDF were not installable in the sandbox (no network), so `crawler/` and the PyMuPDF branch of `pipeline/pdf_extract.py` are untested. Tesseract itself was exercised only if it is not listed as skipped above.
- Real PDF extraction on real J&K documents (including OCR quality).
- Firebase: the rules and `site/assets/js/feedback.js` have not been run against a live project or the emulator. Test in the Firebase console Rules Playground and submit one test review before launch.
- Real-device checks: no browser was available, so layout, tap targets, the calendar and forms were checked only by code and static tests. Open the published site on your Android phone and report anything odd.
- Broken external links: only internal links were checked. There are no real official document links yet.
- AdSense, domain, canonical/sitemap URLs: `site_url` still contains `YOUR-USERNAME/YOUR-REPO`.

## Not implemented (clearly)

- Crawl4AI (optional JavaScript rendering): not added; add only if a checked source needs it.
- Automatic collection of schools, scholarships and calendar items (official school search uses CAPTCHA; add by pull request).
- A web admin panel (deliberate: use the GitHub app and Firebase console, see `docs/ADMIN_GUIDE.md`).
- Live API or AI integration (see `docs/API_PLAN.md`).
