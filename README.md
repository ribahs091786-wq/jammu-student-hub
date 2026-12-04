# Jammu Student Hub (working name)

An independent, open-source education information website for **JKBOSE - Jammu Division, Classes 6-12**. India only: Kashmir Division, CBSE and other Indian state boards can be added later as data. It is **not** a government website.

> **Honest status:** the website, search, calendar, school directory, feedback forms (Firebase code), data pipeline, crawler and workflows are built and tested **in a sandbox**. **No real government data has been collected.** The site currently shows clearly marked DEMO records (`site/config.js` -> `demo: true`). No source is switched on. Nothing has run on GitHub yet.

## What is inside
| Folder | What |
|---|---|
| `site/` | The static website (HTML, CSS, vanilla JS, JSON data, SVG images) |
| `tools/` | `build_site.py` (generates pages, sitemap, robots), `make_demo.py`, `make_test_report.py` |
| `pipeline/` | classify, dedupe, verify, robots, PDF/OCR, check sources, run pipeline, publish data, validator |
| `crawler/` | Scrapy spider (reads only active sources, obeys robots.txt, never submits forms) |
| `data/` | registries (boards, regions, sources), real records (empty for now), history, review queue, logs |
| `schemas/` | the data contract (JSON Schema) |
| `firebase/` | draft database rules for reviews, help requests, admin replies |
| `docs/` | architecture, admin guide, Android deploy guide, asset inventory with prompts, API plan, test report |
| `.github/` | workflows, issue forms, pull request template |

## Check everything (Python 3.12, nothing to install)
```
python tools/build_site.py
python -m pipeline.validate_data
python -m unittest discover -s tests -v
```
Start here on a phone: `docs/DEPLOY_ANDROID.md`. Results of the last test run: `docs/TEST_REPORT.md`.

## Principles
Official sources only. Respect robots.txt and site terms. Never bypass CAPTCHA or login. Never invent data. OCR or uncertain data is never auto-verified. Link to original documents instead of copying them.

Licence: MIT for the code. Documents belong to their publishers. See `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`.
