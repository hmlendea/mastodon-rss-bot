"""Content processing for RSS feed entries."""

import re
import urllib.request
from typing import Any, Optional

from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from logging_config import get_logger


logger = get_logger()


def extract_title(feed_entry: Any, linked_page: Optional[Any]) -> str:
    """Extract the title from feed entry or linked page."""
    if hasattr(feed_entry, "title") and feed_entry.title:
        return feed_entry.title

    if linked_page is not None:
        title_node = linked_page.find("title")
        if title_node is None:
            title_node = linked_page.find("meta", property="og:title")
        if title_node is not None:
            return str(title_node)

    return ""


def is_ad_title(title: str) -> bool:
    """Check if the title indicates an ad."""
    return "(P)" in title


def is_missing_title(title: str) -> bool:
    """Check if the title is missing."""
    return bool(re.match(r"^[ ]*- [A-Z][a-z]*$", title))


def extract_linked_page(link: Optional[str]) -> Optional[Any]:
    """Fetch the linked page HTML."""
    if link is None:
        return None

    try:
        user_agent = UserAgent().firefox
        request = urllib.request.Request(link, headers={"User-Agent": user_agent})
        response = urllib.request.urlopen(request).read()
        return BeautifulSoup(response.decode("UTF-8"), "lxml")
    except Exception as ex:
        logger.debug("Failed to fetch linked page %s: %s", link, ex)
        return None


def extract_media_urls(feed_entry: Any) -> list[str]:
    """Extract media URLs from feed entry summary."""
    media_urls = []

    if hasattr(feed_entry, "summary") and feed_entry.summary:
        for match in re.finditer(r"https://pbs.twimg.com/[^ \xa0\"]*", feed_entry.summary):
            media_urls.append(match.group(0))

        for match in re.finditer(r"https://i.redd.it/[a-zA-Z0-9]*.(gif|jpg|mp4|png|webp)", feed_entry.summary):
            media_urls.append(match.group(0))

    return media_urls


def extract_thumbnail_url(linked_page: Optional[Any]) -> Optional[str]:
    """Extract the thumbnail URL from linked page."""
    if linked_page is None:
        return None

    thumbnail_node = linked_page.find("meta", property="og:image")
    if thumbnail_node is None:
        return None

    return str(thumbnail_node)