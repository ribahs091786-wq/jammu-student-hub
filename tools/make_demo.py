"""Writes site/data/demo.json: invented, clearly flagged demo records (development only)."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
SUB = lambda c: ["English","Hindi","Urdu","Mathematics","Science","Social Science"] if c < 11 else ["English","Physics","Chemistry","Mathematics","Biology","Economics"]
ST = ["UNVERIFIED"]
docs, n = [], 0
def add(**k):
    global n; n += 1
    k.update(id=f"demo-{n}", status=ST[0], updated=f"2026-{1+n%11:02d}-{1+n*7%28:02d}", demo=True, url=None)
    docs.append(k)
for c in range(6, 13):
    for s in SUB(c):
        add(type="syllabus", cls=c, subject=s, year="2026-27", title=f"{s} Syllabus", source="JKBOSE website")
        for y in ["2025-26","2024-25","2023-24"]:
            add(type="papers", cls=c, subject=s, year=y, title=f"{s} Question Paper", source="JKBOSE website")
for c in (10, 11, 12):
    for y in ["2025-26","2024-25"]:
        add(type="results", cls=c, subject=None, year=y, title=f"Class {c} Annual Result Notice", source="JKBOSE website")
    add(type="dates", cls=c, subject=None, year="2026-27", title=f"Class {c} Annual Examination Date Sheet", source="JKBOSE website")
for i, t in enumerate(["Winter Vacation Notice — Jammu Division","Re-evaluation Application Notice","Admit Card Distribution Circular","Syllabus Revision Circular","Academic Session Calendar Notice"]):
    add(type="notices", cls=None, subject=None, year=["2026-27","2025-26","2024-25"][i%3], title=t, source="School Education Department")
for i, (t, el, st, la, state) in enumerate([("Pre-Matric Scholarship","Students of Classes 6–10 meeting scheme criteria","2026-08-01","2026-11-30","open"),("Post-Matric Scholarship","Students of Classes 11–12 meeting scheme criteria","2026-07-15","2026-10-31","closed"),("Merit Scholarship","High scorers in Class 10 board exams","2026-09-01","2027-01-15","open")]):
    add(type="scholarships", cls=None, subject=None, year="2026-27", title=t+" (demo)", source="Ministry of Education",
        eligibility=el, start=st, last_date=la, scheme_state=state, documents=["Identity proof","Marksheet","Income certificate"])
schools = []
for d in ["Jammu","Samba","Kathua","Udhampur","Reasi","Ramban","Doda","Kishtwar","Rajouri","Poonch"]:
    for l, lv in zip("ABC", ["Primary","Middle","High"]):
        schools.append(dict(id=f"demo-{d}-{l}".lower(), name=f"Demo Government School {l} — {d}", district=d, level=lv, udise=None, head="Not publicly available", phone=None, status="UNVERIFIED", source="UDISE+ (demo)", updated="2026-01-01", demo=True))
cal = [dict(date=d, title=t, kind=k, source="Demo", status="UNVERIFIED", demo=True) for d, t, k in [
 ("2026-12-14","Demo: Public holiday","holiday"),("2026-12-20","Demo: Pre-board test begins","exam"),("2026-12-25","Demo: Public holiday","holiday"),
 ("2026-12-28","Demo: Winter break begins","academic"),("2027-01-12","Demo: School reopens","academic"),("2027-01-26","Demo: Republic Day","holiday"),("2027-02-10","Demo: Practical exams begin","exam")]]
(R/"site/data").mkdir(exist_ok=True)
json.dump(dict(documents=docs, schools=schools, calendar=cal), open(R/"site/data/demo.json","w"), indent=0)
print(len(docs), "demo docs", len(schools), "demo schools", len(cal), "demo events")
