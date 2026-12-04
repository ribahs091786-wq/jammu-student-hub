# Read-only API plan (NOT implemented as a live service)

The site's JSON files are already a **static, read-only data feed** once deployed: `site/data/documents.json`, `schools.json`, `calendar.json`. There is **no search server and no live API**. GitHub Pages cannot run one.

## Possible future endpoints (needs a small server or serverless host, not built)
| Endpoint | Purpose |
|---|---|
| `GET /documents?q=&class=&subject=&year=&type=` | search documents |
| `GET /documents/{id}` | details, source, verification, history |
| `GET /syllabus`, `/papers`, `/notices` | filtered lists |
| `GET /schools?district=` | school records |
| `GET /sources` and `/sources/{id}` | source registry and verification policy |

Every response would include `source`, `status`, `reason`, `updated` and `checked`, exactly as the static JSON does. Records come from `data/documents/current/` through `pipeline/publish_data.py`.

## AI tools
The core site needs no AI. A future read-only API (or an OpenAPI file pointing at the static JSON) could be connected to ChatGPT Actions, Claude, Gemini or others without changing the data. Nothing is wired to any provider today.
