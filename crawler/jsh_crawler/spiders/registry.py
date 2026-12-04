"""Discovers document links on ACTIVE sources of data/registry/sources.json.
It only lists links (url, title, found_on). Downloading, classification and verification happen in
pipeline/run_pipeline.py. It never submits forms, solves CAPTCHAs or logs in.
NOT TESTED against any real site (Scrapy is not installable in the build sandbox)."""
import json
from pathlib import Path
from urllib.parse import urlparse

import scrapy

ROOT = Path(__file__).resolve().parents[3]
DOC_EXT = (".pdf", ".doc", ".docx", ".xls", ".xlsx")


def active_sources():
    rows = json.loads((ROOT / "data/registry/sources.json").read_text(encoding="utf-8"))["sources"]
    ok = []
    for s in rows:
        c = s["checks"]
        if s["active"] and s["crawl_method"] == "scrapy" and c["accessibility_checked"] and c["robots_checked"] and c["terms_checked"]:
            ok.append(s)
    return ok


class RegistrySpider(scrapy.Spider):
    name = "registry"

    def start_requests(self):
        srcs = active_sources()
        if not srcs:
            self.logger.warning("No active sources with crawl_method 'scrapy'. Nothing to crawl.")
        for s in srcs:
            host = urlparse(s["base_url"]).netloc
            yield scrapy.Request(s["base_url"], callback=self.parse, meta={"source_id": s["id"], "host": host})

    def parse(self, response):
        sid, host = response.meta["source_id"], response.meta["host"]
        for a in response.css("a[href]"):
            url = response.urljoin(a.attrib["href"])
            p = urlparse(url)
            if p.scheme != "https":
                continue
            text = " ".join(t.strip() for t in a.css("*::text").getall() if t.strip())
            if p.path.lower().endswith(DOC_EXT):
                yield {"source_id": sid, "url": url, "title": text or p.path.rsplit("/", 1)[-1], "found_on": response.url}
            elif p.netloc == host:
                yield response.follow(url, callback=self.parse, meta={"source_id": sid, "host": host})
