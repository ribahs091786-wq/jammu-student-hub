"""robots.txt handling. Conservative: if robots.txt cannot be read reliably, do not crawl."""
import urllib.request
import urllib.error
from urllib.robotparser import RobotFileParser
from urllib.parse import urlsplit

USER_AGENT = "JammuStudentHubBot/0.1 (education info project; contact via repository issues)"


def is_allowed(robots_txt, url, agent=USER_AGENT):
    rp = RobotFileParser()
    rp.parse(robots_txt.splitlines())
    return rp.can_fetch(agent, url)


def fetch_robots(base_url, timeout=20):
    """Return (status, text). status: 'ok' | 'missing' (404/410) | 'error'. Network call."""
    p = urlsplit(base_url)
    req = urllib.request.Request(f"{p.scheme}://{p.netloc}/robots.txt", headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return "ok", r.read(500_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return ("missing", "") if e.code in (404, 410) else ("error", "")
    except Exception:
        return "error", ""


def may_crawl(status, text, url):
    if status == "missing":
        return True
    if status == "ok":
        return is_allowed(text, url)
    return False
