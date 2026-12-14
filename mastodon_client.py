"""Mastodon API client wrapper for Mastodon RSS Bot."""

import os
import re
from typing import Optional

from mastodon import Mastodon
from logging_config import get_logger


logger = get_logger()


def create_app_if_needed(instance: str, rss_feed_domain: str) -> str:
    """Create Mastodon app if it doesn't exist, return secret file path."""
    secret_file = f"app_{instance}.secret"

    if not os.path.isfile(secret_file):
        Mastodon.create_app(
            rss_feed_domain,
            api_base_url=f"https://{instance}",
            to_file=secret_file,
        )
        logger.info("Successfully created the application on instance %s", instance)

    return secret_file


def create_mastodon_api(instance: str, access_token: str) -> Mastodon:
    """Create Mastodon API client."""
    return Mastodon(
        access_token=access_token,
        api_base_url=f"https://{instance}",
    )


def post_status(
    mastodon_api: Mastodon,
    status: str,
    media_ids: Optional[list[str]] = None,
    language: str = "en",
) -> Optional[dict]:
    """Post a status to Mastodon."""
    try:
        toot = mastodon_api.status_post(
            status,
            in_reply_to_id=None,
            media_ids=media_ids,
            sensitive=False,
            visibility="public",
            spoiler_text=None,
            language=language,
        )
        return toot
    except Exception as ex:
        logger.error("Failed to post status: %s", ex)
        return None


def extract_rss_feed_domain(rss_feed_url: str) -> str:
    """Extract domain from RSS feed URL."""
    return re.sub(r"^[a-z]*://", "", rss_feed_url)