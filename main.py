#!/usr/bin/env python3
"""AI Daily Digest - 主入口"""

import json
import logging
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from fetcher import load_feeds, fetch_single_feed
from summarizer import summarize

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

CATEGORY_NAMES = {
    "industry": "行业媒体",
    "lab": "AI 实验室",
    "research": "学术研究",
    "community": "社区讨论",
    "chinese": "中文媒体",
    "other": "其他",
}


def fetch_all(config):
    """抓取所有 RSS 源"""
    max_per_feed = config.get("max_articles_per_feed", 10)
    articles_by_cat = defaultdict(list)

    for feed in config["feeds"]:
        articles = fetch_single_feed(feed, max_articles=max_per_feed)
        cat = CATEGORY_NAMES.get(feed.get("category", "other"), "其他")
        articles_by_cat[cat].extend(articles)

    total = sum(len(v) for v in articles_by_cat.values())
    logger.info(f"Total articles fetched: {total}")

    # 限制总数
    max_total = config.get("max_articles_total", 50)
    if total > max_total:
        for cat in articles_by_cat:
            ratio = max_total / total
            keep = max(3, int(len(articles_by_cat[cat]) * ratio))
            articles_by_cat[cat] = articles_by_cat[cat][:keep]

    return dict(articles_by_cat)


def save_digest(content, output_dir):
    """保存日报到文件"""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    date_str = datetime.now().strftime("%Y-%m-%d")
    filename = f"ai-digest-{date_str}.md"
    filepath = Path(output_dir) / filename
    filepath.write_text(content, encoding="utf-8")
    logger.info(f"Digest saved to {filepath}")
    return filepath


def main():
    config_path = sys.argv[1] if len(sys.argv) > 1 else "feeds.json"
    config = load_feeds(config_path)

    logger.info("=== AI Daily Digest ===")
    logger.info(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

    # 1. 抓取
    articles_by_cat = fetch_all(config)
    if not any(articles_by_cat.values()):
        logger.warning("No articles fetched, exiting.")
        sys.exit(1)

    # 2. AI 摘要
    model = config.get("anthropic_model", "claude-sonnet-4-20250514")
    digest = summarize(articles_by_cat, model=model)

    # 3. 加标题头
    date_str = datetime.now().strftime("%Y年%m月%d日")
    header = f"# AI 日报 - {date_str}\n\n"
    header += f"> 自动生成于 {datetime.now().strftime('%H:%M')} | "
    total = sum(len(v) for v in articles_by_cat.values())
    header += f"共处理 {total} 篇文章\n\n---\n\n"
    full_content = header + digest

    # 4. 保存
    output_dir = config.get("output_dir", "./output")
    filepath = save_digest(full_content, output_dir)

    print(f"\nDigest saved: {filepath}")
    return filepath


if __name__ == "__main__":
    main()
