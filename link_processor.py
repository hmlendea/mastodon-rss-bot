"""Link processing for Mastodon RSS Bot."""

import re
from typing import Any, Optional

from logging_config import get_logger


logger = get_logger()


def extract_shortlink(linked_page: Optional[Any]) -> Optional[str]:
    """Extract shortlink from linked page."""
    if linked_page is None:
        return None

    shortlink_node = linked_page.find("link", rel="shortlink")
    if shortlink_node is None:
        return None

    shortlink = str(shortlink_node)
    shortlink = shortlink.replace('<link href="', "")
    shortlink = re.sub(r'".*', "", shortlink)
    return shortlink


def apply_privacy_frontends(url: str) -> str:
    """Apply privacy frontend transformations to URL."""
    url = url.replace("old.reddit.com", "reddit.com")
    url = url.replace("reddit.com", "libreddit.kavin.rocks")
    url = url.replace("twitter.com", "nitter.net")
    url = url.replace("youtube.com", "yewtu.be")
    return url


def clean_url(url: str) -> str:
    """Clean URL by removing www, utm params, and trailing slash."""
    url = url.replace("www.", "")
    url = re.sub(r"\?utm.*$", "", url)
    url = re.sub(r"/$", "", url)
    return url


def process_link(
    feed_entry_link: str,
    linked_page: Optional[Any],
    use_shortlink: bool,
    use_privacy_frontends: bool,
    monetise_links: bool,
) -> str:
    """Process the feed entry link according to configuration."""
    link = feed_entry_link

    if use_shortlink:
        shortlink = extract_shortlink(linked_page)
        if shortlink:
            link = shortlink

    if use_privacy_frontends:
        link = apply_privacy_frontends(link)

    link = clean_url(link)

    if monetise_links:
        return f"https://shrinkme.io/st?api=81ad7e29077269bcae6dc1773d87abbabeaa9aa8&url={link}"

    return link