from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOT_NAME = "jsh_crawler"
SPIDER_MODULES = ["jsh_crawler.spiders"]
USER_AGENT = "JammuStudentHubBot/0.1 (education info project; contact via repository issues)"
ROBOTSTXT_OBEY = True            # never turn this off
DOWNLOAD_DELAY = 2               # seconds between requests to one site
CONCURRENT_REQUESTS_PER_DOMAIN = 1
AUTOTHROTTLE_ENABLED = True
RETRY_TIMES = 2
DEPTH_LIMIT = 2
CLOSESPIDER_PAGECOUNT = 300      # hard cap per run
COOKIES_ENABLED = False
FEEDS = {str(ROOT / "data/logs/crawl/discovered.jsonl"): {"format": "jsonlines", "overwrite": True, "encoding": "utf8"}}
LOG_LEVEL = "INFO"
