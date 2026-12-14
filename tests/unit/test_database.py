"""Unit tests for database.py."""

import sqlite3

import pytest

from database import get_last_entry_posted, init_db, save_posted_entry


class TestInitDb:
    def test_creates_entries_table(self, db_path: Path):
        """init_db creates entries table with correct schema."""
        init_db()
        conn = sqlite3.connect(db_path)
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='entries'"
        )
        table = cursor.fetchone()
        assert table is not None
        conn.close()

    def test_idempotent(self, db_path: Path):
        """Calling init_db twice does not error."""
        init_db()
        init_db()  # Should not raise


class TestGetLastEntryPosted:
    def test_returns_none_for_unknown_hash(self, initialized_db: sqlite3.Connection):
        """Unknown hash returns None."""
        result = get_last_entry_posted("unknown-hash", "user", "instance")
        assert result is None

    def test_returns_row_for_known_hash(self, initialized_db: sqlite3.Connection):
        """Known hash returns row."""
        save_posted_entry("hash1", "toot1", "url1", "user1", "instance1")
        result = get_last_entry_posted("hash1", "user1", "instance1")
        assert result is not None
        assert result["feed_entry_id"] == "hash1"
        assert result["toot_id"] == "toot1"


class TestSavePostedEntry:
    def test_inserts_row(self, initialized_db: sqlite3.Connection):
        """save_posted_entry inserts row."""
        save_posted_entry("hash2", "toot2", "url2", "user2", "instance2")
        result = get_last_entry_posted("hash2", "user2", "instance2")
        assert result is not None
        assert result["toot_id"] == "toot2"

    def test_allows_duplicate_hash_different_user(self, initialized_db: sqlite3.Connection):
        """Same hash with different user/instance is allowed."""
        save_posted_entry("hash3", "toot3", "url3", "user3", "instance3")
        save_posted_entry("hash3", "toot4", "url4", "user4", "instance4")
        result1 = get_last_entry_posted("hash3", "user3", "instance3")
        result2 = get_last_entry_posted("hash3", "user4", "instance4")
        assert result1 is not None
        assert result2 is not None
        assert result1["toot_id"] == "toot3"
        assert result2["toot_id"] == "toot4"