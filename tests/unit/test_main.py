"""Unit tests for main.py helper functions."""

import pytest

from main import apply_text_replacements, apply_dynamic_tags, truncate_toot


class TestApplyTextReplacements:
    def test_replaces_romanian_abbreviations(self):
        """Romanian abbreviations are replaced."""
        text = "etc. și a.i. sau d.p.d.v."
        result = apply_text_replacements(text, "ro", {})
        assert "etcetera" in result
        assert "și așa" in result
        assert "din punct de vedere" in result

    def test_replaces_english_abbreviations(self):
        """English abbreviations are replaced."""
        text = "etc. and e.g. or i.e."
        result = apply_text_replacements(text, "en", {})
        assert "etcetera" in result
        assert "for example" in result
        assert "that is" in result

    def test_no_replacements_for_unknown_language(self):
        """Unknown language uses no replacements."""
        text = "etc. și a.i."
        result = apply_text_replacements(text, "fr", {})
        assert result == text

    def test_custom_replacements(self):
        """Custom replacements are applied."""
        text = "Hello WORLD"
        result = apply_text_replacements(text, "en", {"WORLD": "world"})
        assert "world" in result


class TestApplyDynamicTags:
    def test_adds_tags_when_not_present(self):
        """Tags are added when not already in text."""
        text = "This is a post"
        result = apply_dynamic_tags(text, "en", ["#tag1", "#tag2"], {})
        assert "#tag1" in result
        assert "#tag2" in result

    def test_does_not_duplicate_tags(self):
        """Tags already present are not duplicated."""
        text = "This is a post #tag1"
        result = apply_dynamic_tags(text, "en", ["#tag1", "#tag2"], {})
        assert result.count("#tag1") == 1
        assert "#tag2" in result

    def test_dynamic_tags_replacement(self):
        """Dynamic tag replacements are applied."""
        text = "Post about Python"
        result = apply_dynamic_tags(text, "en", ["#python"], {"python": "#programming"})
        assert "#programming" in result


class TestTruncateToot:
    def test_truncates_long_text(self):
        """Text longer than max_length is truncated."""
        text = "a" * 600
        result = truncate_toot(text, "en", max_length=500)
        assert len(result) <= 500
        assert result.endswith("...")

    def test_keeps_short_text_unchanged(self):
        """Text shorter than max_length is unchanged."""
        text = "Short post"
        result = truncate_toot(text, "en", max_length=500)
        assert result == text

    def test_collapses_multiple_spaces(self):
        """Multiple spaces are collapsed."""
        text = "Word1    Word2"
        result = truncate_toot(text, "en", max_length=500)
        assert "  " not in result

    def test_collapses_double_hash(self):
        """Double hash is collapsed to single."""
        text = "##tag"
        result = truncate_toot(text, "en", max_length=500)
        assert result == "#tag"