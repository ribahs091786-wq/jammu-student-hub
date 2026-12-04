"""Verification rules (see docs/VERIFICATION_POLICY.md). Stdlib only."""
PUBLISHABLE = {"VERIFIED_OFFICIAL", "OFFICIAL_NOT_FULLY_VERIFIED", "SUPPLEMENTARY", "SUPERSEDED", "SOURCE_UNAVAILABLE"}


def assign_status(trust_level, fetch_ok, method, confidence, conflicts, review_state):
    """Return (status, reason). OCR / low-confidence / conflicted records can never be
    VERIFIED_OFFICIAL without a recorded human approval."""
    if not fetch_ok:
        return "SOURCE_UNAVAILABLE", "The last attempt to fetch this file failed."
    if trust_level == "supplementary":
        return "SUPPLEMENTARY", "Not an official source; shown for convenience only."
    if trust_level not in ("official_primary", "official_secondary"):
        return "UNVERIFIED", "The source is not a recognised official source."
    if conflicts:
        return "OFFICIAL_NOT_FULLY_VERIFIED", "Official source, but conflicting information was found: " + "; ".join(conflicts)
    uncertain = method == "ocr" or confidence != "high"
    if uncertain and review_state != "approved":
        why = "text was machine-read by OCR" if method == "ocr" else "details could not be confirmed automatically"
        return "OFFICIAL_NOT_FULLY_VERIFIED", f"Official source, but {why}; waiting for human review."
    if uncertain:
        return "VERIFIED_OFFICIAL", "Official source; details approved by a human reviewer."
    return "VERIFIED_OFFICIAL", "Fetched from an official domain, file fingerprint recorded, no conflicts."


def should_publish(record):
    """Only records that meet the policy reach the public site."""
    return (record["verification"]["status"] in PUBLISHABLE
            and record["review"]["state"] in ("not_required", "approved"))
