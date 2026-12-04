"""Turns crawler output into reviewed document records.

Input : data/logs/crawl/discovered.jsonl (written by the Scrapy spider)
Output: data/documents/current/**, data/documents/history/**, data/review/queue.json, run log
Network access is isolated in fetch(); process_item() is pure and unit-tested.
Run:  python -m pipeline.run_pipeline
"""
import copy
import json
import os
import re
import tempfile
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from . import classify as C, dedupe as D, pdf_extract as P, robots as R, verify as V

ROOT = Path(__file__).resolve().parent.parent
MAX_BYTES = 25 * 1024 * 1024
OFFICIAL_SUFFIXES = (".gov.in", ".nic.in")


def _load(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default


def active_sources(root=ROOT):
    out = []
    for s in _load(root / "data/registry/sources.json", {"sources": []})["sources"]:
        c = s["checks"]
        if s["active"] and c["accessibility_checked"] and c["robots_checked"] and c["terms_checked"] and c["last_check_date"]:
            out.append(s)
    return out


def is_official_domain(url, source):
    host = urlsplit(url).hostname or ""
    own = urlsplit(source["base_url"]).hostname or ""
    if host == own:
        return True
    return source["trust_level"] != "supplementary" and host.endswith(OFFICIAL_SUFFIXES)


def _slug(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")


def make_id(board, region, dtype, cls, subject, year, sha):
    parts = [board, region, dtype, str(cls) if cls else "", _slug(subject), year or "", sha[:8]]
    return _slug("-".join(p for p in parts if p))[:120]


def _title(item):
    t = (item.get("title") or "").strip()
    if len(t) < 3:
        t = os.path.basename(urlsplit(item["url"]).path) or "Untitled document"
    return t[:200]


def _region(source, root):
    want = _load(root / "config/platform.json", {}).get("initial_scope", {}).get("region_id")
    return want if want in source["region_ids"] else source["region_ids"][0]


def process_item(item, fetched, source, existing, today, extract_fn=None, root=ROOT):
    """Returns {"action", "record", "superseded", "needs_review"}."""
    url = item["url"]
    none = {"action": "skip", "record": None, "superseded": None, "needs_review": False}
    if not fetched.get("ok"):
        for r in existing:
            if D.normalize_url(r["original_url"]) == D.normalize_url(url) and r["verification"]["status"] != "SUPERSEDED":
                upd = copy.deepcopy(r)
                upd["last_checked"] = today
                upd["verification"] = {"status": "SOURCE_UNAVAILABLE", "conflicts": r["verification"]["conflicts"],
                                       "reason": "The last check failed (" + str(fetched.get("error", "unknown"))[:80] + "). Showing the previous record."}
                return {**none, "action": "unavailable", "record": upd}
        return none
    data = fetched["content"]
    sha = D.sha256_bytes(data)
    kind, old = D.find_duplicate(url, sha, existing)
    if kind == "same_file":
        upd = copy.deepcopy(old)
        upd["last_checked"] = today
        if upd["verification"]["status"] != "SUPERSEDED":
            st, why = V.assign_status(upd["source"]["trust_level"], True, upd["extraction"]["method"],
                                      upd["extraction"]["metadata_confidence"], upd["verification"]["conflicts"], upd["review"]["state"])
            upd["verification"]["status"], upd["verification"]["reason"] = st, why
        return {**none, "action": "skip_duplicate", "record": upd}
    is_pdf = fetched.get("content_type", "").lower().startswith("application/pdf") or url.lower().endswith(".pdf")
    ext = extract_fn(data) if (extract_fn and is_pdf) else {"ok": False, "method": "none", "text": "", "machine_extracted": False}
    method = ext["method"] if ext.get("ok") else "none"
    cl = C.classify(_title(item), ext.get("text", "") if ext.get("ok") else "")
    status, reason = V.assign_status(source["trust_level"], True, method, cl["metadata_confidence"], [], "pending")
    review = "not_required" if status in ("VERIFIED_OFFICIAL", "SUPPLEMENTARY") else "pending"
    region = _region(source, root)
    rid = make_id(source["board_id"], region, cl["document_type"], cl["class"], cl["subject"], cl["academic_year"], sha)
    rec = {"id": rid, "title": _title(item), "board_id": source["board_id"], "region_id": region,
           "document_type": cl["document_type"], "class": cl["class"], "subject": cl["subject"], "district_id": None,
           "academic_year": cl["academic_year"], "publication_date": cl["publication_date"],
           "source": {"source_id": source["id"], "source_name": source["name"], "trust_level": source["trust_level"]},
           "original_url": url, "last_checked": today, "last_updated": today, "sha256": sha,
           "verification": {"status": status, "reason": reason, "conflicts": []},
           "version": {"number": 1, "supersedes": None, "superseded_by": None},
           "extraction": {"method": method, "machine_extracted": bool(ext.get("machine_extracted")), "metadata_confidence": cl["metadata_confidence"]},
           "review": {"state": review, "reviewer": None, "reviewed_at": None},
           "redistribution": {"mirrored": False, "note": "Linked to the original; not copied."}}
    sup = None
    if kind == "same_url_changed":
        sup = copy.deepcopy(old)
        sup["verification"] = {"status": "SUPERSEDED", "conflicts": old["verification"]["conflicts"],
                               "reason": "Replaced by a newer version of this document at the same address."}
        sup["version"]["superseded_by"] = rid
        sup["last_checked"] = today
        rec["version"] = {"number": old["version"]["number"] + 1, "supersedes": old["id"], "superseded_by": None}
    return {"action": "new_version" if sup else "new", "record": rec, "superseded": sup, "needs_review": review == "pending"}


def fetch(url, retries=2, timeout=60):
    last = "unknown"
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": R.USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                body = r.read(MAX_BYTES + 1)
                if len(body) > MAX_BYTES:
                    return {"ok": False, "error": "file too large"}
                return {"ok": True, "content": body, "content_type": r.headers.get("Content-Type", "")}
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}"
            if e.code < 500:
                break
        except Exception as e:
            last = type(e).__name__
        time.sleep(5 * (attempt + 1))
    return {"ok": False, "error": last}


def default_extract(data):
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        f.write(data)
        path = f.name
    try:
        return P.extract_pdf(path)
    finally:
        os.unlink(path)


def load_current(root):
    recs = []
    for f in sorted((root / "data/documents/current").rglob("*.json")):
        recs += json.loads(f.read_text(encoding="utf-8"))
    return recs


def save_current(root, recs):
    groups = {}
    for r in recs:
        groups.setdefault((r["board_id"], r["region_id"], r["document_type"]), []).append(r)
    for (b, g, t), rs in groups.items():
        p = root / "data/documents/current" / b / g / f"{t}.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(sorted(rs, key=lambda x: x["id"]), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def append_history(root, rec, today):
    p = root / "data/documents/history" / rec["board_id"] / rec["region_id"] / f"{rec['id']}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    snaps = _load(p, [])
    snaps.append({"snapshot_date": today, "record": rec})
    p.write_text(json.dumps(snaps, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_queue(root, recs, today):
    items = [{"id": r["id"], "title": r["title"], "url": r["original_url"], "status": r["verification"]["status"],
              "reason": r["verification"]["reason"]} for r in recs if r["review"]["state"] == "pending"]
    p = root / "data/review/queue.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"generated": today, "items": items}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return len(items)


def run(root=ROOT, fetch_fn=fetch, extract_fn=default_extract, robots_fn=R.fetch_robots, sleep=time.sleep, today=None, delay=2.0):
    today = today or date.today().isoformat()
    sources = {s["id"]: s for s in active_sources(root)}
    summary = {"date": today, "active_sources": len(sources), "items_seen": 0, "new": 0, "new_version": 0, "duplicates": 0,
               "unavailable": 0, "blocked_by_robots": 0, "skipped_non_official": 0, "skipped_unknown_source": 0}
    existing = load_current(root)
    if not sources:
        summary["note"] = "No active sources. Nothing was fetched. Activate sources only after the checks in docs/ADMIN_GUIDE.md."
    else:
        lf = root / "data/logs/crawl/discovered.jsonl"
        items = [json.loads(x) for x in lf.read_text(encoding="utf-8").splitlines() if x.strip()] if lf.exists() else []
        robots = {sid: robots_fn(s["base_url"]) for sid, s in sources.items()}
        by_id = {r["id"]: i for i, r in enumerate(existing)}
        for item in items:
            summary["items_seen"] += 1
            s = sources.get(item.get("source_id"))
            if not s:
                summary["skipped_unknown_source"] += 1
                continue
            if not is_official_domain(item["url"], s):
                summary["skipped_non_official"] += 1
                continue
            if not R.may_crawl(*robots[s["id"]], item["url"]):
                summary["blocked_by_robots"] += 1
                continue
            res = process_item(item, fetch_fn(item["url"]), s, existing, today, extract_fn, root)
            sleep(delay)
            if res["superseded"]:
                existing[by_id[res["superseded"]["id"]]] = res["superseded"]
                append_history(root, res["superseded"], today)
            rec = res["record"]
            if res["action"] in ("new", "new_version"):
                by_id[rec["id"]] = len(existing)
                existing.append(rec)
                summary["new" if res["action"] == "new" else "new_version"] += 1
            elif res["action"] in ("skip_duplicate", "unavailable"):
                existing[by_id[rec["id"]]] = rec
                summary["duplicates" if res["action"] == "skip_duplicate" else "unavailable"] += 1
        save_current(root, existing)
    summary["review_queue_size"] = write_queue(root, existing, today)
    logp = root / "data/logs/crawl" / f"run-{today}.json"
    logp.parent.mkdir(parents=True, exist_ok=True)
    logp.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
