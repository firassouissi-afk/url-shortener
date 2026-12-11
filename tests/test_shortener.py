"""Tests for URL validation, storage, and click tracking."""

import pytest

from main import URLStore


def test_short_url_resolves_and_counts_clicks(tmp_path):
    """Stored links resolve to their URL and count redirects."""
    store = URLStore(tmp_path / "links.sqlite3")
    code = store.create("https://example.com/path")

    assert store.resolve(code) == "https://example.com/path"
    assert store.clicks(code) == 1


def test_invalid_url_and_unknown_code(tmp_path):
    """Unsafe URL schemes and missing codes are rejected."""
    store = URLStore(tmp_path / "links.sqlite3")
    with pytest.raises(ValueError):
        store.create("javascript:alert(1)")
    assert store.resolve("missing") is None
