"""Media handling for Mastodon RSS Bot."""

import re
from typing import Any, Optional

import requests
from fake_useragent import UserAgent
from mastodon import Mastodon
from logging_config import get_logger


logger = get_logger()


def transform_twitter_media_url(url: str) -> str:
    """Transform Twitter media URL to Nitter URL."""
    nitter_url = url.replace("https://pbs.twimg.com/media/", "https://nitter.unixfox.eu/pic/media%2F")
    nitter_url = nitter_url.replace("?format=", ".")
    nitter_url = re.sub(r"&amp;name=[^&]*", "", nitter_url)
    return nitter_url


def download_media(url: str) -> Optional[bytes]:
    """Download media from URL."""
    try:
        user_agent = UserAgent().firefox
        headers = {"User-Agent": user_agent}
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        return response.content
    except Exception as ex:
        logger.debug("Failed to download media from %s: %s", url, ex)
        return None


def upload_media(
    mastodon_api: Mastodon,
    media_content: bytes,
    mime_type: str,
) -> Optional[str]:
    """Upload media to Mastodon and return media ID."""
    try:
        media_posted = mastodon_api.media_post(media_content, mime_type=mime_type)
        return media_posted["id"]
    except Exception as ex:
        logger.debug("Failed to upload media: %s", ex)
        return None


def process_media_urls(
    mastodon_api: Mastodon,
    media_urls: list[str],
    linked_page: Optional[Any],
    include_link_thumbnail: bool,
) -> list[str]:
    """Process media URLs and upload to Mastodon."""
    toot_media = []
    media_urls_posted = []

    # Transform Twitter URLs
    transformed_urls = []
    for url in media_urls:
        if "pbs.twimg.com" in url:
            transformed_urls.append(transform_twitter_media_url(url))
        else:
            transformed_urls.append(url)

    # Add thumbnail if enabled
    if include_link_thumbnail and linked_page is not None:
        thumbnail_url = extract_thumbnail_url(linked_page)
        if thumbnail_url:
            transformed_urls.append(thumbnail_url)

    # Upload each media
    for media_url in transformed_urls:
        if media_url is None or media_url == "None" or media_url in media_urls_posted:
            continue

        media_content = download_media(media_url)
        if media_content is None:
            logger.debug("Skipping media (download failed): %s", media_url)
            continue

        # Determine mime type from URL or use default
        mime_type = "image/jpeg"
        if media_url.endswith(".png"):
            mime_type = "image/png"
        elif media_url.endswith(".gif"):
            mime_type = "image/gif"
        elif media_url.endswith(".webp"):
            mime_type = "image/webp"
        elif media_url.endswith(".mp4"):
            mime_type = "video/mp4"

        media_id = upload_media(mastodon_api, media_content, mime_type)
        if media_id:
            toot_media.append(media_id)
            media_urls_posted.append(media_url)
        else:
            logger.debug("Skipping media (upload failed): %s", media_url)

    # Also check feed entry links for images
    linked_links = getattr(linked_page, "links", None)
    if linked_links:
        for link in linked_links:
            if "image" in link.type and link.href not in media_urls_posted:
                media_content = download_media(link.href)
                if media_content:
                    media_id = upload_media(mastodon_api, media_content, link.type)
                    if media_id:
                        toot_media.append(media_id)
                        media_urls_posted.append(link.href)

    return toot_media


def extract_thumbnail_url(linked_page: Optional[Any]) -> Optional[str]:
    """Extract the thumbnail URL from linked page."""
    if linked_page is None:
        return None

    thumbnail_node = linked_page.find("meta", property="og:image")
    if thumbnail_node is None:
        return None

    thumbnail_url = str(thumbnail_node)
    thumbnail_url = thumbnail_url.replace('<meta content="', "")
    thumbnail_url = re.sub(r'".*', "", thumbnail_url)
    return thumbnail_url