"""Utility functions for Mastodon RSS Bot."""

import importlib.util
import os
from typing import Any, Optional, TypeVar


T = TypeVar("T")


def detect_content_language(text: str) -> str:
    """Detect content language based on diacritics and keywords."""
    language = "en"

    if any(diacritic in text for diacritic in ("ă", "â", "î", "ș", "ț", "Ă", "Â", "Î", "Ș", "Ț")):
        language = "ro"
    else:
        language = "en"

    if language != "en":
        if any(keyword in text for keyword in (" and ", " its ", " of ", " the ", " was ")):
            language = "en"

    if language != "ro":
        if any(keyword in text for keyword in (" de la ", " miliarde ")):
            language = "ro"

    if any(keyword in text for keyword in (" al patrulea ", "mbasadorul", "interzis")):
        language = "ro"

    return language


def try_import(filepath: str, module_name: str) -> Optional[Any]:
    """Dynamically import a module from a file path."""
    if not os.path.exists(filepath):
        return None

    spec = importlib.util.spec_from_file_location(module_name, filepath)
    if spec is None or spec.loader is None:
        return None

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    return module