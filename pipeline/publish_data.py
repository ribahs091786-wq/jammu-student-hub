"""Builds site/data/documents.json from data/documents/current (only records that meet the policy).
Run:  python -m pipeline.publish_data"""
import json
from pathlib import Path

from .verify import should_publish

ROOT = Path(__file__).resolve().parent.parent
TYPE_MAP = {"syllabus": "syllabus", "question_paper": "papers", "model_paper": "papers", "result": "results",
            "date_sheet": "dates", "notification": "notices", "holiday_calendar": "notices", "scholarship": "scholarships"}


def to_site(r):
    return {"id": r["id"], "type": TYPE_MAP.get(r["document_type"], "library"), "cls": r["class"], "subject": r["subject"],
            "year": r["academic_year"], "title": r["title"], "source": r["source"]["source_name"],
            "status": r["verification"]["status"], "reason": r["verification"]["reason"],
            "updated": r["last_updated"][:10], "checked": r["last_checked"][:10], "url": r["original_url"], "demo": False}


def publish(root=ROOT):
    recs = []
    for f in sorted((root / "data/documents/current").rglob("*.json")):
        recs += json.loads(f.read_text(encoding="utf-8"))
    pub = sorted((to_site(r) for r in recs if should_publish(r)), key=lambda x: x["updated"], reverse=True)
    out = root / "site/data/documents.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(pub, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return len(pub), len(recs) - len(pub)


if __name__ == "__main__":
    n, held = publish()
    print(f"published {n} records, withheld {held} (pending review or not publishable)")
