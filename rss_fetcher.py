"""RSS feed fetching and parsing for Mastodon RSS Bot."""

import hashlib
from datetime import datetime
from typing import Any

import feedparser
from logging_config import get_logger


logger = get_logger()


def fetch_feed(rss_feed_url: str) -> feedparser.FeedParserDict:
    """Fetch and parse an RSS feed."""
    try:
        feed = feedparser.parse(rss_feed_url)
        if feed.bozo:
            logger.warning("Feed parsing had issues: %s", feed.bozo_exception)
        return feed
    except Exception as ex:
        logger.error("Failed to fetch feed %s: %s", rss_feed_url, ex)
        raise


def get_entry_id(feed_entry: Any) -> str:
    """Generate a unique ID for a feed entry."""
    if hasattr(feed_entry, "id") and feed_entry.id:
        entry_id = feed_entry.id
    elif hasattr(feed_entry, "link") and feed_entry.link:
        entry_id = feed_entry.link
    elif hasattr(feed_entry, "title") and feed_entry.title:
        entry_id = feed_entry.title
    elif hasattr(feed_entry, "published_parsed") and feed_entry.published_parsed:
        entry_id = str(feed_entry.published_parsed)
    else:
        entry_id = str(feed_entry.updated_parsed)

    return hashlib.md5(entry_id.encode()).hexdigest()


def get_entry_date(feed_entry: Any) -> datetime:
    """Get the publication date of a feed entry."""
    if hasattr(feed_entry, "published_parsed") and feed_entry.published_parsed:
        date_raw = feed_entry.published_parsed
    else:
        date_raw = feed_entry.updated_parsed

    return datetime(
        date_raw.tm_year,
        date_raw.tm_mon,
        date_raw.tm_mday,
        date_raw.tm_hour,
        date_raw.tm_min,
        date_raw.tm_sec,
    )