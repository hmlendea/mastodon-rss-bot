"""Unit tests for utils.py."""

import pytest

from utils import detect_content_language, try_import


class TestDetectContentLanguage:
    def test_detects_romanian_diacritics(self):
        """Text with diacritics returns 'ro'."""
        result = detect_content_language("Și eu am fost acolo")
        assert result == "ro"

    def test_detects_romanian_keywords(self):
        """Text with RO keywords returns 'ro'."""
        result = detect_content_language("pentru cu și în")
        assert result == "ro"

    def test_detects_english(self):
        """English text returns 'en'."""
        result = detect_content_language("the and for with")
        assert result == "en"

    def test_defaults_english_on_empty(self):
        """Empty text returns 'en'."""
        result = detect_content_language("")
        assert result == "en"

    def test_mixed_text_prefers_romanian(self):
        """Text with both languages prefers Romanian if diacritics present."""
        result = detect_content_language("the and pentru cu")
        assert result == "ro"


class TestTryImport:
    def test_returns_module_when_exists(self):
        """Existing module returns module object."""
        result = try_import("json")
        assert result is not None
        assert hasattr(result, "loads")

    def test_returns_none_when_missing(self):
        """Missing module returns None."""
        result = try_import("nonexistent_module_xyz_12345")
        assert result is None