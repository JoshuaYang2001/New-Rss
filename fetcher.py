"""RSS Feed Fetcher - 抓取并解析 RSS 源"""

import feedparser
import httpx
import json
import logging
from datetime import datetime, timedelta
from dateutil import parser as date_parser

logger = logging.getLogger(__name__)


def load_feeds(config_path="feeds.json"):
    with open(config_path, "r") as f:
        return json.load(f)


def fetch_single_feed(feed_config, max_articles=10, since_hours=24):
    """抓取单个 RSS 源，返回文章列表"""
    name = feed_config["name"]
    url = feed_config["url"]
    category = feed_config.get("category", "other")
    cutoff = datetime.now() - timedelta(hours=since_hours)

    logger.info(f"Fetching: {name}")
    try:
        resp = httpx.get(url, timeout=15, follow_redirects=True, headers={
            "User-Agent": "AI-Daily-Digest/1.0"
        })
        feed = feedparser.parse(resp.text)
    except Exception as e:
        logger.warning(f"Failed to fetch {name}: {e}")
        return []

    articles = []
    for entry in feed.entries[:max_articles]:
        published = None
        for date_field in ("published", "updated", "created"):
            raw = getattr(entry, date_field, None)
            if raw:
                try:
                    published = date_parser.parse(raw, ignoretz=True)
                    break
                except Exception:
                    continue

        if published and published < cutoff:
            continue

        summary = getattr(entry, "summary", "") or ""
        if len(summary) > 1000:
            summary = summary[:1000] + "..."

        articles.append({
            "title": getattr(entry, "title", "Untitled"),
            "link": getattr(entry, "link", ""),
            "summary": summary,
            "source": name,
            "category": category,
            "published": published.isoformat() if published else None,
        })

    logger.info(f"  {name}: got {len(articles)} articles")
    return articles
