"""Main entry point for Mastodon RSS Bot."""

import sys
from datetime import datetime, timedelta
from typing import Any

from cli import parse_args
from config import get_config
from database import init_db, get_last_entry_posted, save_posted_entry
from rss_fetcher import fetch_feed, get_entry_id, get_entry_date
from content_processor import (
    extract_title,
    extract_linked_page,
    is_ad_title,
    is_missing_title,
    extract_media_urls,
)
from media_handler import process_media_urls
from link_processor import process_link
from mastodon_client import (
    create_app_if_needed,
    create_mastodon_api,
    post_status,
    extract_rss_feed_domain,
)
from utils import detect_content_language, try_import
from logging_config import setup_logging, get_logger


def apply_text_replacements(text: str, language: str, text_replacements: Any) -> str:
    """Apply text replacements if module is available."""
    if text_replacements and hasattr(text_replacements, "apply"):
        return text_replacements.apply(text, language)
    return text


def apply_dynamic_tags(text: str, language: str, tags_to_add: str, dynamic_tags: Any) -> str:
    """Apply dynamic tags if module is available."""
    all_tags = tags_to_add or ""

    if dynamic_tags and hasattr(dynamic_tags, "get"):
        generated = dynamic_tags.get(text, language)
        if generated:
            all_tags += " " + generated

    if not all_tags:
        return text

    filtered_tags = []
    for tag in all_tags.split():
        if "#" not in tag:
            filtered_tags.append(tag)
            continue
        if tag.lower() not in text.lower() and tag.lower() not in [t.lower() for t in filtered_tags]:
            filtered_tags.append(tag)

    if filtered_tags:
        return text + "\n\n" + " ".join(filtered_tags)

    return text


def truncate_toot(text: str, language: str, max_length: int = 500) -> str:
    """Truncate toot to maximum length with language-specific abbreviations."""
    if len(text) <= max_length:
        return text

    if language == "ro":
        replacements = {
            " aproximativ ": " aprox. ",
            " de exemplu ": " de ex. ",
            " deoarece ": " ptc. ",
            " din cauza că ": " ptc. ",
            " din motiv că ": " ptc. ",
            " este ": " e ",
            " în timp ce ": " cât timp ",
            " pe motiv că ": " ptc. ",
            " pe motivul că ": " ptc. ",
            " pentru ": " pt. ",
            " pentru că ": " ptc. ",
            " pentru motivul că ": " ptc. ",
            " spre exemplu ": " de ex. ",
            " și ": " & ",
            "Aproximativ ": "Aprox. ",
            "De exemplu ": "De ex. ",
            "Este ": "E ",
            "Pentru ": "Pt. ",
            "Pentru că ": "Ptc. ",
            "Spre exemplu ": "Spre ex. ",
        }
    else:
        replacements = {
            " and ": " & ",
            " are not ": " aren't ",
            " because ": " b/c ",
            " do not ": " don't ",
            " had not ": " hadn't ",
            " has not ": " hasn't ",
            " have not ": " haven't ",
            " I am ": " I'm ",
            " information ": " info ",
            " is not ": " isn't ",
            " it is ": " it's ",
            " that is ": " that's ",
            " they are ": " they're ",
            " we are ": " we're ",
            " will not ": " won't ",
            " without ": " w/o ",
            " you are ": " you're ",
        }

    for old, new in replacements.items():
        text = text.replace(old, new)

    text = text.replace(". ", ".").replace(", ", ",").replace("? ", "?").replace("! ", "!")
    text = text.replace("##", "#")

    return text[:max_length]


def main() -> int:
    """Main entry point."""
    setup_logging()
    logger = get_logger()

    args = parse_args()
    config = get_config()

    rss_feed_url = args.rss
    mastodon_instance = args.instance
    mastodon_username = args.username
    mastodon_access_token = args.access_token
    tags_to_add = args.tags_to_add
    days_to_check = args.days_to_check

    if not all([rss_feed_url, mastodon_instance, mastodon_username, mastodon_access_token]):
        logger.error("Missing required arguments (--rss, --instance, --username, --access-token)")
        return 1

    rss_feed_domain = extract_rss_feed_domain(rss_feed_url)

    init_db()
    create_app_if_needed(mastodon_instance, rss_feed_domain)

    try:
        mastodon_api = create_mastodon_api(mastodon_instance, mastodon_access_token)
    except Exception as ex:
        logger.error("Failed to log %s into %s: %s", mastodon_username, mastodon_instance, ex)
        return 1

    dynamic_tags = try_import("dynamic_tags.py", "dynamic_tags")
    text_replacements = try_import("text_replacements.py", "text_replacements")

    feed = fetch_feed(rss_feed_url)
    logger.info("Retrieved %d feed entries", len(feed.entries))

    toots_count = 0
    for feed_entry in reversed(feed.entries):
        feed_entry_id = get_entry_id(feed_entry)
        logger.info("Entry found: %s", feed_entry_id)

        last = get_last_entry_posted(feed_entry_id, mastodon_username, mastodon_instance)

        feed_entry_date = get_entry_date(feed_entry)
        feed_entry_age = datetime.now() - feed_entry_date

        logger.debug("Date = %s", feed_entry_date)
        logger.debug("Age = %s", feed_entry_age)

        if last is not None or feed_entry_age >= timedelta(days=days_to_check):
            continue

        logger.info("Processing...")

        linked_page = extract_linked_page(feed_entry.link) if feed_entry.link else None

        title = extract_title(feed_entry, linked_page)

        if is_ad_title(title):
            logger.info("This article is an ad! Skipping...")
            continue

        if is_missing_title(title):
            logger.warning("The title is missing!")
            continue

        toot_language = detect_content_language(title)
        toot_body = apply_text_replacements(title, toot_language, text_replacements)

        media_urls = extract_media_urls(feed_entry)
        toot_media = process_media_urls(
            mastodon_api,
            media_urls,
            linked_page,
            config.include_link_thumbnail,
        )

        if config.include_link:
            link = process_link(
                feed_entry.link,
                linked_page,
                config.use_shortlink,
                config.use_privacy_frontends,
                config.monetise_links,
            )
            toot_body += f"\n\n🔗 {link}"

        if config.include_author and hasattr(feed_entry, "authors") and feed_entry.authors:
            toot_body += f"\nby {feed_entry.authors[0].name}"

        toot_body = apply_dynamic_tags(toot_body, toot_language, tags_to_add, dynamic_tags)
        toot_body = truncate_toot(toot_body, toot_language)

        logger.info("Posting: %s", toot_body[:100])

        toot = post_status(mastodon_api, toot_body, toot_media, toot_language)
        if toot and "id" in toot:
            save_posted_entry(feed_entry_id, toot["id"], rss_feed_url, mastodon_username, mastodon_instance)

        toots_count += 1
        if toots_count >= config.maximum_toots_count:
            logger.info("Exiting... Reached the maximum number of toots per run!")
            break

    return 0


if __name__ == "__main__":
    sys.exit(main())