"""Dependency-free data validator (Python standard library only).

Implements the small subset of JSON Schema used by files in /schemas, plus
project-specific verification rules that JSON Schema cannot express.

Run:  python -m pipeline.validate_data
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

OFFICIAL_TRUST = {"official_primary", "official_secondary"}


def _type_ok(value, expected):
    names = expected if isinstance(expected, list) else [expected]
    for n in names:
        if n == "null" and value is None:
            return True
        if n == "string" and isinstance(value, str):
            return True
        if n == "boolean" and isinstance(value, bool):
            return True
        if n == "integer" and isinstance(value, int) and not isinstance(value, bool):
            return True
        if n == "number" and isinstance(value, (int, float)) and not isinstance(value, bool):
            return True
        if n == "array" and isinstance(value, list):
            return True
        if n == "object" and isinstance(value, dict):
            return True
    return False


def validate_schema(value, schema, path="$"):
    """Return a list of error strings (empty list means valid)."""
    errors = []
    if "type" in schema and not _type_ok(value, schema["type"]):
        return [f"{path}: expected type {schema['type']}, got {type(value).__name__}"]
    if value is None:
        return errors
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: {value!r} not in {schema['enum']}")
    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            errors.append(f"{path}: shorter than {schema['minLength']}")
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            errors.append(f"{path}: longer than {schema['maxLength']}")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{path}: {value!r} does not match {schema['pattern']}")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path}: below minimum {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{path}: above maximum {schema['maximum']}")
    if isinstance(value, list) and "items" in schema:
        for i, item in enumerate(value):
            errors += validate_schema(item, schema["items"], f"{path}[{i}]")
    if isinstance(value, dict):
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{path}: missing required field '{key}'")
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in props:
                    errors.append(f"{path}: unexpected field '{key}'")
        for key, sub in props.items():
            if key in value:
                errors += validate_schema(value[key], sub, f"{path}.{key}")
    return errors


def check_verification_rules(doc):
    """Project rules (DRAFT, finalised in Stage 6). Returns list of errors.

    A record may only carry VERIFIED_OFFICIAL when ALL hold:
      - source trust level is official (primary/secondary)
      - there are no recorded conflicts
      - it is not OCR-derived or low-confidence, UNLESS a human approved it
    SUPERSEDED records must point to their replacement.
    """
    errors = []
    status = doc["verification"]["status"]
    ext = doc["extraction"]
    review = doc["review"]
    if status == "VERIFIED_OFFICIAL":
        if doc["source"]["trust_level"] not in OFFICIAL_TRUST:
            errors.append("VERIFIED_OFFICIAL requires an official source")
        if doc["verification"]["conflicts"]:
            errors.append("VERIFIED_OFFICIAL cannot have unresolved conflicts")
        if ext["method"] == "ocr" or ext["metadata_confidence"] == "low":
            if not (review["state"] == "approved" and review["reviewer"] and review["reviewed_at"]):
                errors.append("OCR/low-confidence record cannot be VERIFIED_OFFICIAL without human approval")
    if status == "SUPERSEDED" and not doc["version"]["superseded_by"]:
        errors.append("SUPERSEDED record must set version.superseded_by")
    if doc["source"]["trust_level"] == "supplementary" and status in ("VERIFIED_OFFICIAL", "OFFICIAL_NOT_FULLY_VERIFIED"):
        errors.append("Supplementary sources cannot carry an official status")
    return errors


def load_json(rel):
    with open(ROOT / rel, encoding="utf-8") as fh:
        return json.load(fh)


def validate_registry():
    errors = []
    schema = load_json("schemas/source.schema.json")
    sources = load_json("data/registry/sources.json")["sources"]
    seen = set()
    for s in sources:
        errors += [f"source {s.get('id')}: {e}" for e in validate_schema(s, schema)]
        if s.get("id") in seen:
            errors.append(f"duplicate source id {s.get('id')}")
        seen.add(s.get("id"))
        c = s.get("checks", {})
        if s.get("active") and not (c.get("accessibility_checked") and c.get("robots_checked") and c.get("terms_checked") and c.get("last_check_date")):
            errors.append(f"source {s.get('id')}: active without completed accessibility/robots/terms checks")
    return errors


def validate_documents():
    errors = []
    schema = load_json("schemas/document.schema.json")
    for f in sorted((ROOT / "data/documents/current").rglob("*.json")):
        records = json.loads(f.read_text(encoding="utf-8"))
        for r in records:
            errs = validate_schema(r, schema)
            errors += [f"{f.name}:{r.get('id')}: {e}" for e in errs]
            if not errs:
                errors += [f"{f.name}:{r['id']}: {e}" for e in check_verification_rules(r)]
    return errors


def validate_site_data():
    """Real (non-demo) public data. Demo records live only in site/data/demo.json."""
    errors = []
    schema = load_json("schemas/site_document.schema.json")
    for r in load_json("site/data/documents.json"):
        errors += [f"site documents.json:{r.get('id')}: {e}" for e in validate_schema(r, schema)]
    for name in ("schools", "calendar"):
        for r in load_json(f"site/data/{name}.json"):
            if r.get("demo") is not False:
                errors.append(f"site/data/{name}.json: record without demo=false (demo data belongs in demo.json)")
    return errors


def main():
    errors = validate_registry() + validate_documents() + validate_site_data()
    if errors:
        print("VALIDATION FAILED")
        for e in errors:
            print(" -", e)
        return 1
    print("Validation passed (registry + document records present in data/).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
