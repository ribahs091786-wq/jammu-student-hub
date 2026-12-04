"""Rule-based metadata detection (stdlib only). Never invents: returns None when unsure."""
import re
from datetime import date

SUBJECTS = [  # order matters: longer/more specific first
    ("Social Science", ["social science", "social studies"]), ("Mathematics", ["mathematics", "maths", "math"]),
    ("Science", ["science"]), ("English", ["english"]), ("Hindi", ["hindi"]), ("Urdu", ["urdu"]),
    ("Physics", ["physics"]), ("Chemistry", ["chemistry"]), ("Biology", ["biology"]), ("Economics", ["economics"]),
]
ROMAN = {"vi": 6, "vii": 7, "viii": 8, "ix": 9, "x": 10, "xi": 11, "xii": 12}
RULES = [
    ("date_sheet", r"date\s*-?\s*sheet|datesheet|time\s*table|schedule of (?:the )?exam"),
    ("model_paper", r"model (?:question )?paper|sample (?:question )?paper"),
    ("question_paper", r"question paper|previous year|past paper|\bqp\b"),
    ("syllabus", r"syllabus|curriculum|course structure"),
    ("result", r"\bresults?\b|gazette"),
    ("scholarship", r"scholarship|stipend"),
    ("holiday_calendar", r"holiday|vacation|academic calendar|calendar"),
    ("notification", r"notification|circular|\bnotice\b|\border\b"),
]
MONTHS = {m: i + 1 for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july",
                                          "august", "september", "october", "november", "december"])}


def detect_class(text):
    t = text.lower()
    found = set()
    for m in re.finditer(r"\b(?:class|std|standard)\s*[-:]?\s*(\d{1,2})(?:st|nd|rd|th)?\b", t):
        found.add(int(m.group(1)))
    for m in re.finditer(r"\b(\d{1,2})(?:st|nd|rd|th)\b", t):
        found.add(int(m.group(1)))
    for m in re.finditer(r"\b(?:class|std|standard)\s*[-:]?\s*(xii|xi|x|ix|viii|vii|vi)\b", t):
        found.add(ROMAN[m.group(1)])
    found = {n for n in found if 6 <= n <= 12}
    return found.pop() if len(found) == 1 else None


def detect_subject(text):
    t = text.lower()
    found = []
    for name, keys in SUBJECTS:
        for k in keys:
            pat = r"\b" + re.escape(k) + r"\b"
            if re.search(pat, t):
                found.append(name)
                t = re.sub(pat, " ", t)
    found = list(dict.fromkeys(found))
    return found[0] if len(found) == 1 else None


def detect_academic_year(text):
    years = set()
    for m in re.finditer(r"\b(20\d{2})\s*[-\u2013/]\s*(20\d{2}|\d{2})\b", text):
        a, b = int(m.group(1)), int(m.group(2)[-2:])
        if (a + 1) % 100 == b:
            years.add(f"{a}-{b:02d}")
    return years.pop() if len(years) == 1 else None


def _iso(y, m, d):
    try:
        return date(y, m, d).isoformat()
    except ValueError:
        return None


def detect_dates(text):
    out = []
    for m in re.finditer(r"\b(\d{1,2})[/.-](\d{1,2})[/.-](20\d{2})\b", text):
        out.append(_iso(int(m.group(3)), int(m.group(2)), int(m.group(1))))
    for m in re.finditer(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]+),?\s+(20\d{2})\b", text):
        mo = MONTHS.get(m.group(2).lower())
        if mo:
            out.append(_iso(int(m.group(3)), mo, int(m.group(1))))
    return sorted({d for d in out if d})


def detect_publication_date(text):
    d = detect_dates(text)
    return d[0] if len(d) == 1 else None


def detect_document_type(text):
    t = text.lower()
    hits = [k for k, p in RULES if re.search(p, t)]
    if len(hits) > 1 and "notification" in hits:
        hits.remove("notification")
    if not hits:
        return "other_official", "low"
    return hits[0], ("high" if len(hits) == 1 else "medium")


def classify(title, text=""):
    dtype, conf = detect_document_type(title)
    if conf == "low" and text:
        dtype, conf = detect_document_type(text[:1500])
        conf = "low" if conf == "high" else conf
    cls, subj = detect_class(title), detect_subject(title)
    if dtype in ("syllabus", "question_paper", "model_paper") and conf == "high" and not (cls and subj):
        conf = "medium"
    return {"document_type": dtype, "class": cls, "subject": subj,
            "academic_year": detect_academic_year(title) or detect_academic_year(text[:1500]),
            "publication_date": detect_publication_date(title) or detect_publication_date(text[:1500]),
            "metadata_confidence": conf}
