"""Command-line interface for Mastodon RSS Bot."""

import argparse
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class CliArgs:
    """Parsed command-line arguments."""
    rss: Optional[str]
    instance: Optional[str]
    username: Optional[str]
    access_token: Optional[str]
    tags_to_add: Optional[str]
    days_to_check: Optional[int]


def parse_args() -> CliArgs:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description="Mastodon RSS Bot")
    parser.add_argument("--rss", help="RSS feed URL")
    parser.add_argument("--instance", help="Mastodon instance URL")
    parser.add_argument("--username", help="Mastodon username")
    parser.add_argument("--access-token", help="Mastodon access token")
    parser.add_argument("--tags-to-add", help="Comma-separated tags to add")
    parser.add_argument("--days-to-check", type=int, help="How many days back to check")

    args = parser.parse_args()

    return CliArgs(
        rss=args.rss,
        instance=args.instance,
        username=args.username,
        access_token=args.access_token,
        tags_to_add=args.tags_to_add,
        days_to_check=args.days_to_check,
    )