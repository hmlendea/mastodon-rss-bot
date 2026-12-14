"""Unit tests for config.py."""

import json
from pathlib import Path

import pytest

from config import Config, load_config


class TestConfigFromDict:
    def test_creates_config_from_valid_dict(self):
        """Valid dict creates Config with correct values."""
        data = {
            "include_author": True,
            "include_link": False,
            "include_link_thumbnail": False,
            "use_privacy_frontends": False,
            "use_shortlink": False,
            "monetise_links": False,
            "maximum_toots_count": 5,
        }
        config = Config.from_dict(data)
        assert config.include_author is True
        assert config.include_link is False
        assert config.include_link_thumbnail is False
        assert config.use_privacy_frontends is False
        assert config.use_shortlink is False
        assert config.monetise_links is False
        assert config.maximum_toots_count == 5

    def test_monetise_links_defaults_true(self):
        """monetise_links defaults to True when missing."""
        data = {
            "include_author": False,
            "include_link": True,
            "include_link_thumbnail": True,
            "use_privacy_frontends": True,
            "use_shortlink": True,
            "maximum_toots_count": 1,
        }
        config = Config.from_dict(data)
        assert config.monetise_links is True

    def test_raises_on_missing_keys(self):
        """Missing required keys raise ConfigurationError."""
        with pytest.raises(Exception):
            Config.from_dict({})


class TestLoadConfig:
    def test_loads_existing_config(self, sample_config_json: Path):
        """Loads existing config.json."""
        config = load_config()
        assert config.include_link is True

    def test_creates_config_from_sample_when_missing(self, temp_dir: Path, monkeypatch: pytest.MonkeyPatch):
        """When config.json absent, copies sample.config.json."""
        monkeypatch.chdir(temp_dir)
        sample_path = Path("sample.config.json")
        sample_path.write_text(json.dumps({
            "include_author": False,
            "include_link": True,
            "include_link_thumbnail": True,
            "use_privacy_frontends": True,
            "use_shortlink": True,
            "monetise_links": True,
            "maximum_toots_count": 1,
        }))
        config = load_config()
        assert config.maximum_toots_count == 1
        assert Path("config.json").exists()

    def test_raises_on_malformed_json(self, sample_config_json: Path, monkeypatch: pytest.MonkeyPatch):
        """Malformed config.json raises JSONDecodeError."""
        monkeypatch.chdir(sample_config_json.parent)
        with pytest.raises(json.JSONDecodeError):
            load_config()

    def test_raises_on_missing_keys(self, sample_config_json_missing_keys: Path, monkeypatch: pytest.MonkeyPatch):
        """Missing required keys raise error."""
        monkeypatch.chdir(sample_config_json_missing_keys.parent)
        with pytest.raises(Exception):
            load_config()