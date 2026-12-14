"""Database operations for Mastodon RSS Bot."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Optional

from exceptions import DatabaseError
from logging_config import get_logger


logger = get_logger()

DB_PATH = "cache.db"


@contextmanager
def get_connection():
    """Context manager for database connections."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    except sqlite3.Error as ex:
        logger.error("Database error: %s", ex)
        raise DatabaseError(f"Database operation failed: {ex}") from ex
    finally:
        conn.close()


def init_db() -> None:
    """Initialize the database schema."""
    try:
        with get_connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS entries (
                    feed_entry_id TEXT,
                    toot_id TEXT,
                    rss_feed_url TEXT,
                    mastodon_username TEXT,
                    mastodon_instance TEXT
                )
                """
            )
            conn.commit()
    except sqlite3.Error as ex:
        logger.error("Failed to initialize database: %s", ex)
        raise DatabaseError(f"Database initialization failed: {ex}") from ex


def get_last_entry_posted(
    entry_id: str, username: str, instance: str
) -> Optional[sqlite3.Row]:
    """Get the last posted entry for a feed entry."""
    try:
        with get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM entries WHERE feed_entry_id = ? AND mastodon_username = ? AND mastodon_instance = ?",
                (entry_id, username, instance),
            )
            return cursor.fetchone()
    except sqlite3.Error as ex:
        logger.error("Failed to get last entry posted: %s", ex)
        raise DatabaseError(f"Failed to query database: {ex}") from ex


def save_posted_entry(
    feed_entry_id: str,
    toot_id: str,
    feed_url: str,
    username: str,
    instance: str,
) -> None:
    """Save a posted entry to the database."""
    try:
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO entries VALUES (?, ?, ?, ?, ?)",
                (feed_entry_id, toot_id, feed_url, username, instance),
            )
            conn.commit()
    except sqlite3.Error as ex:
        logger.error("Failed to save posted entry: %s", ex)
        raise DatabaseError(f"Failed to save to database: {ex}") from ex
