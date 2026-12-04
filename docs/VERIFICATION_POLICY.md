# Verification policy (DRAFT - finalised in Stage 6)

Never claimed: "100% accurate". We say where a document came from and how far we checked it.

| Label | Code | Meaning |
|---|---|---|
| VERIFIED OFFICIAL | `VERIFIED_OFFICIAL` | From an official source, hash recorded, metadata not OCR/low-confidence (or a human approved it), no conflicts |
| OFFICIAL SOURCE - NOT FULLY VERIFIED | `OFFICIAL_NOT_FULLY_VERIFIED` | From an official source but metadata is uncertain or unreviewed |
| SUPPLEMENTARY SOURCE | `SUPPLEMENTARY` | Reputable non-official site; never shown as official |
| UNVERIFIED | `UNVERIFIED` | Origin or content not confirmed |
| SUPERSEDED | `SUPERSEDED` | Replaced by a newer document (kept, links to the new one) |
| SOURCE UNAVAILABLE | `SOURCE_UNAVAILABLE` | Last check failed; we do not pretend it succeeded |

## Hard rules (enforced by `pipeline/validate_data.py` and tested)
1. OCR-derived or low-confidence records can never be VERIFIED OFFICIAL without a recorded human approval.
2. Records with unresolved conflicts cannot be VERIFIED OFFICIAL.
3. Supplementary sources can never carry an official label.
4. SUPERSEDED records must point to their replacement; old versions are never deleted.
5. Copies of one document on several sites are one confirmation, not many.
6. Every record shows source name, original link, verification label with a short reason, and last-updated and last-checked dates.

## Admin review (Android-friendly)
The crawler opens a Pull Request listing records needing review. The admin opens it in
the GitHub app, checks the original link, and either merges, comments, or adds a decision
file (`schemas/review_decision.schema.json`). A simpler Issue-form flow is planned for Stage 6 and is **not implemented yet**.
