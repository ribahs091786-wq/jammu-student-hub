"""Duplicate and version detection (stdlib only)."""
import hashlib
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

TRACKING = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "fbclid", "gclid"}


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def normalize_url(url):
    p = urlsplit(url.strip())
    q = urlencode(sorted((k, v) for k, v in parse_qsl(p.query) if k.lower() not in TRACKING))
    path = p.path.rstrip("/") or "/"
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), path, q, ""))


def find_duplicate(url, sha256, existing):
    """Return (kind, record) where kind is 'same_file' | 'same_url_changed' | None.
    same_file: identical bytes already stored (even if found at another URL).
    same_url_changed: same URL now serves different bytes -> a new version."""
    n = normalize_url(url)
    for r in existing:
        if r["sha256"] == sha256:
            return "same_file", r
    for r in existing:
        if normalize_url(r["original_url"]) == n and r["verification"]["status"] != "SUPERSEDED":
            return "same_url_changed", r
    return None, None


def independent_confirmations(records):
    """Copies of one file are ONE confirmation: count distinct hashes only."""
    return len({r["sha256"] for r in records})
