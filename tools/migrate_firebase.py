#!/usr/bin/env python3
"""Map old Jammu Student Hub Firebase records into the new data model.

SAFE BY DESIGN
  * Reads an exported JSON snapshot of the old database. It never connects to
    Firebase and never deletes or overwrites anything on the server.
  * Dry run is the default: it only prints a report.
  * The output is a plain JSON file you import yourself (Firebase console ->
    Realtime Database -> Import JSON), or inspect and copy by hand.
  * Deterministic keys, so running it twice produces the same file (idempotent).

WHAT IT MAPS
  old "reviews"  -> submissions/{legacy-uid}/{id}   type=review, status=new
  old "support"  -> submissions/{legacy-uid}/{id}   type=support, status=new
  old "updates"  -> content/notices/{id}            (report only unless --include-content)

Old reviews are NEVER published to /public/reviews automatically: a human has to
approve each one on the admin page. Old records stay where they are; nothing in
this script removes them.

Usage
  python tools/migrate_firebase.py --in old-export.json
  python tools/migrate_firebase.py --in old-export.json --apply --out migration.json
  python tools/migrate_firebase.py --in old-export.json --apply --out m.json --include-content
"""
import argparse
import hashlib
import json
import pathlib
import sys

LEGACY_UID = "legacy-import"          # old records had no Firebase Auth UID
MAX_MESSAGE = 1500
MAX_CONTACT = 120


def _key(*parts):
    """Stable, readable key so re-runs do not create duplicates."""
    raw = "|".join(str(p) for p in parts)
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:16]


def _num(value, default=0):
    try:
        n = float(value)
    except (TypeError, ValueError):
        return default
    return int(n)


def _text(value, limit):
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False)
    return str(value).strip()[:limit]


def _rating(value):
    try:
        n = int(round(float(value)))
    except (TypeError, ValueError):
        return None
    return n if 1 <= n <= 5 else None


def map_reviews(old_reviews):
    """Old review -> new submission record. Always status=new (needs a human)."""
    out, skipped = {}, []
    for rid, rec in (old_reviews or {}).items():
        if not isinstance(rec, dict):
            skipped.append((rid, "not an object"))
            continue
        message = _text(rec.get("message") or rec.get("text") or rec.get("review"), MAX_MESSAGE)
        if len(message) < 5:
            skipped.append((rid, "message too short or missing"))
            continue
        new_id = _key("review", rid)
        item = {
            "type": "review",
            "message": message,
            "created_at": _num(rec.get("created_at") or rec.get("time") or rec.get("timestamp")),
            "status": "new",
            "migrated_from": "reviews/" + str(rid)[:40],
        }
        rating = _rating(rec.get("rating") or rec.get("stars"))
        if rating:
            item["rating"] = rating
        contact = _text(rec.get("contact") or rec.get("email"), MAX_CONTACT)
        if contact:
            item["contact"] = contact
        name = _text(rec.get("name") or rec.get("display_name"), 40)
        if name:
            item["display_name"] = name
        out[new_id] = item
    return out, skipped


def map_support(old_support):
    """Old support message -> new submission record, status=new."""
    out, skipped = {}, []
    for sid, rec in (old_support or {}).items():
        if not isinstance(rec, dict):
            skipped.append((sid, "not an object"))
            continue
        message = _text(rec.get("message") or rec.get("text") or rec.get("query"), MAX_MESSAGE)
        if len(message) < 5:
            skipped.append((sid, "message too short or missing"))
            continue
        new_id = _key("support", sid)
        item = {
            "type": "support",
            "message": message,
            "created_at": _num(rec.get("created_at") or rec.get("time") or rec.get("timestamp")),
            "status": "new",
            "migrated_from": "support/" + str(sid)[:40],
        }
        contact = _text(rec.get("contact") or rec.get("email") or rec.get("phone"), MAX_CONTACT)
        if contact:
            item["contact"] = contact
        if _text(rec.get("reply") or rec.get("admin_reply"), MAX_MESSAGE):
            item["admin_reply"] = _text(rec.get("reply") or rec.get("admin_reply"), MAX_MESSAGE)
            item["status"] = "resolved"
        out[new_id] = item
    return out, skipped


def map_updates(old_updates):
    """Old notice/update -> new content/notices record."""
    out, skipped = {}, []
    for uid_, rec in (old_updates or {}).items():
        if not isinstance(rec, dict):
            skipped.append((uid_, "not an object"))
            continue
        title = _text(rec.get("title") or rec.get("heading"), 160)
        body = _text(rec.get("body") or rec.get("message") or rec.get("text"), 4000)
        if not title and not body:
            skipped.append((uid_, "no title or body"))
            continue
        out[_key("update", uid_)] = {
            "title": title,
            "body": body,
            "published_at": _num(rec.get("created_at") or rec.get("date") or rec.get("time")),
            "migrated_from": "updates/" + str(uid_)[:40],
        }
    return out, skipped


def build(old, include_content=False):
    """Return (payload, report). Nothing is written here."""
    reviews, rev_skip = map_reviews(old.get("reviews"))
    support, sup_skip = map_support(old.get("support"))
    submissions = dict(reviews)
    submissions.update(support)

    payload = {"submissions": {LEGACY_UID: submissions}} if submissions else {}
    if include_content:
        updates, upd_skip = map_updates(old.get("updates"))
        if updates:
            payload["content"] = {"notices": updates}
    else:
        upd_skip = []

    untouched = [k for k in old.keys() if k not in ("reviews", "support", "updates")]
    report = {
        "reviews_mapped": len(reviews),
        "support_mapped": len(support),
        "notices_mapped": len(payload.get("content", {}).get("notices", {})),
        "skipped": (rev_skip + sup_skip + (upd_skip if include_content else [])),
        "paths_left_untouched": sorted(untouched),
        "published_reviews": 0,
        "note": "Old reviews are mapped as status=new. Approve each one on admin.html before it can appear publicly.",
    }
    return payload, report


def main(argv=None):
    ap = argparse.ArgumentParser(description="Map old Jammu Student Hub Firebase data into the new model (dry run by default).")
    ap.add_argument("--in", dest="src", required=True, help="JSON export of the old Realtime Database")
    ap.add_argument("--out", dest="dst", default="migration.json", help="where to write the mapped JSON when --apply is used")
    ap.add_argument("--apply", action="store_true", help="actually write the output file (otherwise dry run)")
    ap.add_argument("--include-content", action="store_true", help="also map old updates into content/notices")
    args = ap.parse_args(argv)

    src = pathlib.Path(args.src)
    if not src.exists():
        print("Input file not found:", src, file=sys.stderr)
        return 2
    try:
        old = json.loads(src.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print("Input is not valid JSON:", exc, file=sys.stderr)
        return 2
    if not isinstance(old, dict):
        print("Input must be a JSON object of database paths.", file=sys.stderr)
        return 2

    payload, report = build(old, include_content=args.include_content)

    print("MIGRATION REPORT")
    for key, value in report.items():
        print(f"  {key}: {value}")
    print("  target paths:", ", ".join(sorted(payload.keys())) or "(none)")

    if not args.apply:
        print("\nDRY RUN: nothing written. Add --apply --out <file> to produce the import file.")
        return 0

    if not payload:
        print("\nNothing to write: no old reviews or support records were found.")
        return 0

    dst = pathlib.Path(args.dst)
    dst.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("\nWrote", dst, "- import it yourself; this script never touches the live database.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
