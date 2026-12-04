"""Reports whether each registry source is reachable and what its robots.txt says.
It NEVER activates a source: a human must read the site's terms of use first.
Run:  python -m pipeline.check_sources      (needs internet; used by the 'Check sources' workflow)"""
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from . import robots as R

ROOT = Path(__file__).resolve().parent.parent


def fetch_home(url, timeout=25):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": R.USER_AGENT})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return {"reachable": True, "http_status": r.status, "final_url": r.geturl()}
    except Exception as e:
        return {"reachable": False, "http_status": getattr(e, "code", None), "error": type(e).__name__}


def build_report(sources, robots_fn=R.fetch_robots, home_fn=fetch_home, now=None):
    now = now or datetime.now(timezone.utc).isoformat(timespec="seconds")
    out = []
    for s in sources:
        rstat, rtxt = robots_fn(s["base_url"])
        row = {"source_id": s["id"], "base_url": s["base_url"], "checked_at": now, **home_fn(s["base_url"]),
               "robots_status": rstat, "robots_allows_root": R.may_crawl(rstat, rtxt, s["base_url"]),
               "terms_of_use": "NOT CHECKED - a human must read the site terms before activation"}
        out.append(row)
    return {"note": "Report only. No source was activated.", "results": out}


def main():
    sources = json.loads((ROOT / "data/registry/sources.json").read_text(encoding="utf-8"))["sources"]
    rep = build_report(sources)
    p = ROOT / "data/verification/reports/source_checks.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(rep, indent=2) + "\n", encoding="utf-8")
    for r in rep["results"]:
        print(r["source_id"], "reachable" if r["reachable"] else "UNREACHABLE", "robots:", r["robots_status"])


if __name__ == "__main__":
    main()
