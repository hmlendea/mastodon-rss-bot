"""Configuration management for Mastodon RSS Bot."""

import json
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from exceptions import ConfigurationError
from logging_config import get_logger


logger = get_logger()

CONFIG_FILE = "config.json"
SAMPLE_FILE = "sample.config.json"


@dataclass(frozen=True)
class Config:
    """Application configuration."""
    include_author: bool
    include_link: bool
    include_link_thumbnail: bool
    use_privacy_frontends: bool
    use_shortlink: bool
    monetise_links: bool
    maximum_toots_count: int

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Config":
        """Create Config from dictionary with validation."""
        required_keys = {
            "include_author",
            "include_link",
            "include_link_thumbnail",
            "use_privacy_frontends",
            "use_shortlink",
            "maximum_toots_count",
        }
        missing = required_keys - data.keys()
        if missing:
            raise ConfigurationError(f"Missing required configuration keys: {missing}")

        return cls(
            include_author=bool(data["include_author"]),
            include_link=bool(data["include_link"]),
            include_link_thumbnail=bool(data["include_link_thumbnail"]),
            use_privacy_frontends=bool(data["use_privacy_frontends"]),
            use_shortlink=bool(data["use_shortlink"]),
            monetise_links=bool(data.get("monetise_links", True)),
            maximum_toots_count=int(data["maximum_toots_count"]),
        )


def load_config() -> Config:
    """Load configuration from file, creating from sample if needed."""
    config_path = Path(CONFIG_FILE)
    sample_path = Path(SAMPLE_FILE)

    if not config_path.exists():
        if sample_path.exists():
            shutil.copy(sample_path, config_path)
            logger.info("'%s' was missing. Created from '%s'.", CONFIG_FILE, SAMPLE_FILE)
        else:
            raise ConfigurationError(
                f"Missing '{CONFIG_FILE}' and no '{SAMPLE_FILE}' to copy from."
            )

    with config_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    return Config.from_dict(data)


def get_config() -> Config:
    """Get the application configuration (lazy-loaded)."""
    return load_config()