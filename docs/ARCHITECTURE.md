# Architecture (updated after owner feedback)

## 1. Goal
An independent education information platform for the **Indian** education system only (no foreign or international boards). Expansion order: Kashmir Division, CBSE, other Indian state boards. **Board-agnostic core, JKBOSE Jammu
Division (Classes 6-12) as the first "board pack".** Adding Kashmir Division, CBSE or another Indian
state board means adding data and sources, not rewriting code.

## 2. Layers
```
  Official sources (web)            Students (Android Chrome)
        |                                   ^
        v                                   |
 GitHub Actions (scheduled)          GitHub Pages (static site)
  crawl -> extract -> classify ->      HTML/CSS/JS + JSON shards
  dedupe -> verify -> validate               ^           |
        |                                    |           v
        v                                    |     Firebase Realtime DB
  Pull Request (review queue) --merge--> main      (reviews, support, replies)
        ^                                                |
        |                                                v
  Admin (Android: GitHub app / Chrome)          Admin page (Firebase Auth)
```
- **Content** is static JSON in Git. Nothing student-facing depends on a live server.
- **Feedback** (reviews, error reports, support) is the only dynamic part: Firebase.
- If Firebase or a crawl fails, the site still works with the last merged data.

## 3. Scalability model
| Concept | Where | How it scales |
|---|---|---|
| Board | `data/registry/boards.json` | new entry per board |
| Region/division/district | `data/registry/regions.json` | new entry; Kashmir is `planned` |
| Source | `data/registry/sources.json` | maintainers add/disable; `active` needs completed checks |
| Document type | `data/registry/document_types.json` | new entry |
| Records | `data/documents/current/<board>/<region>/<type>.json` | one small file per board+region+type |
| History | `data/documents/history/<board>/<region>/<doc_id>.json` | older versions never deleted |
| Schools | `data/schools/<region>/<district>.json` | one file per district |
| Site data | `site/data/` (generated) | search index sharded per board |

Record IDs are `board-region-type-class-subject-year-shortid` (lowercase, hyphens),
so IDs never collide across boards.

## 4. Feature placement
| Feature | Runs on | Status |
|---|---|---|
| Syllabus, previous 3 years' papers, results, date sheets, notifications, holidays, PDF library | Static pages from JSON | Stages 2-3 |
| Google-like search + filters (class, subject, year, type, board) | Browser (MiniSearch over JSON) | Stage 3 |
| Source, verification status, last-updated on every item | Static render | Stage 2-3 |
| School directory, 10 Jammu Division districts | Static pages | Stage 3-4 (data depends on UDISE+ access) |
| Crawling, PDF text, OCR, duplicate detection, verification | GitHub Actions | Stages 4-7 |
| Document history / superseded tracking | Git + JSON | Stage 6 |
| Admin review of uncertain records | GitHub Pull Requests + decision files | Stage 6 |
| Student reviews, support, error reports, admin replies | Firebase Realtime DB | Stage 8 (planned) |
| Ads | AdSense after approval | Later, see ADSENSE_READINESS.md |
| Live API / AI chat | Needs a server | Not planned for v1 |

"Previous 3 years" is `question_paper_years_window` in `config/platform.json`. We only
list papers that official sources actually publish; missing years show "Not published
on a checked official source".

## 5. Folder structure
```
.
|- README.md  LICENSE  .gitignore
|- config/platform.json            scope, schedule, safety switches
|- schemas/                        JSON Schemas (the data contract)
|- data/
|  |- registry/                    boards, regions+districts, sources, document types
|  |- documents/current/ , history/
|  |- schools/
|  |- verification/reports/
|  |- review/ (queue.json, decisions/)
|  `- logs/crawl/
|- site/                           static website (Stage 2+) ; site/data generated
|- crawler/                        Scrapy project, Crawl4AI optional (Stage 4)
|- pipeline/                       validate, pdf, ocr, classify, dedupe, verify
|- firebase/database.rules.json    DRAFT rules (untested)
|- tests/                          unittest (stdlib only)
|- docs/                           architecture, policies, guides, design tokens
`- .github/workflows/              validate.yml now; crawl/deploy later
```

## 6. Theme
White/light surfaces, navy `#0B1F4B` headings, royal blue `#2347C5` actions, soft
`#F5F8FF` background. No dark mode in v1 and no gaming styling. Tokens: `docs/design/tokens.json`
(contrast checked by an automated test).

## 7. Key limits and risks
- Official sites may block automation, change layout, or serve scanned PDFs; coverage will be partial at first.
- UDISE+/KYS use search forms/CAPTCHA that we will not bypass; school data may be limited to openly downloadable reports.
- GitHub Pages is static; Firebase is the only dynamic piece and has its own free-tier limits (verify current values).
- Scheduled GitHub Actions in a repo with no activity for 60 days can be paused.
- Source URLs in the registry are the owner's starting points and are **unconfirmed**.


## 8. Build status (updated)
Data flow now implemented in code: `crawler/` (link discovery, active sources only) -> `pipeline/run_pipeline.py` (robots check, download, duplicate/version detection, classify, PDF/OCR, verify) -> `data/documents/current|history` + `data/review/queue.json` -> human pull-request review -> `pipeline/publish_data.py` -> `site/data/documents.json` -> `tools/build_site.py` -> GitHub Pages. Only records with `review.state` of `not_required` or `approved` are published. Tested with fake downloads; never run against a real website.
