"""Pytest configuration and fixtures for Mastodon RSS Bot tests."""

import json
import sqlite3
import tempfile
from pathlib import Path
from typing import Generator

import pytest


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for tests."""
    with tempfile.TemporaryDirectory() as tmp:
        yield Path(tmp)


@pytest.fixture
def sample_config_json(temp_dir: Path) -> Path:
    """Create a sample config.json file."""
    config = {
        "include_author": False,
        "include_link": True,
        "include_link_thumbnail": True,
        "use_privacy_frontends": True,
        "use_shortlink": True,
        "monetise_links": True,
        "maximum_toots_count": 1,
    }
    config_path = temp_dir / "config.json"
    config_path.write_text(json.dumps(config))
    return config_path


@pytest.fixture
def sample_config_json_minimal(temp_dir: Path) -> Path:
    """Create a minimal config.json file (missing optional keys)."""
    config = {
        "include_author": False,
        "include_link": True,
        "include_link_thumbnail": True,
        "use_privacy_frontends": True,
        "use_shortlink": True,
        "maximum_toots_count": 1,
    }
    config_path = temp_dir / "config.json"
    config_path.write_text(json.dumps(config))
    return config_path


@pytest.fixture
def sample_config_json_invalid(temp_dir: Path) -> Path:
    """Create an invalid config.json file."""
    config_path = temp_dir / "config.json"
    config_path.write_text("{ invalid json }")
    return config_path


@pytest.fixture
def sample_config_json_missing_keys(temp_dir: Path) -> Path:
    """Create a config.json file with missing required keys."""
    config_path = temp_dir / "config.json"
    config_path.write_text("{}")
    return config_path


@pytest.fixture
def db_path(temp_dir: Path) -> Path:
    """Create a temporary database path."""
    return temp_dir / "cache.db"


@pytest.fixture
def db_connection(db_path: Path) -> Generator[sqlite3.Connection, None, None]:
    """Create a database connection for testing."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    yield conn
    conn.close()


@pytest.fixture
def initialized_db(db_connection: sqlite3.Connection) -> sqlite3.Connection:
    """Initialize the database schema."""
    db_connection.execute(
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
    db_connection.commit()
    return db_connection


@pytest.fixture
def sample_feed_entry() -> dict:
    """Sample feed entry for testing."""
    return {
        "id": "test-entry-1",
        "title": "Test Article Title",
        "link": "https://example.com/article",
        "summary": "Test summary with https://pbs.twimg.com/media/abc123.jpg",
        "published_parsed": (2024, 1, 15, 10, 30, 0, 0, 0, 0),
    }