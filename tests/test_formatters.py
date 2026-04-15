"""Tests for the output formatters."""
from __future__ import annotations

import json

from slug_jp.formatters import format_json, format_plain


def test_plain_is_just_the_slug():
    assert format_plain("tokyo-tawa") == "tokyo-tawa"


def test_plain_empty_slug():
    assert format_plain("") == ""


def test_json_contains_all_fields():
    out = format_json("東京タワー", "tokyo-tawa", ["tokyo", "tawa"], False)
    parsed = json.loads(out)
    assert parsed == {
        "input": "東京タワー",
        "slug": "tokyo-tawa",
        "tokens": ["tokyo", "tawa"],
        "truncated": False,
    }


def test_json_preserves_japanese_input():
    out = format_json("日本語", "nihongo", ["nihongo"], False)
    # Non-ASCII should survive (ensure_ascii=False).
    assert "日本語" in out


def test_json_truncated_flag_serializes():
    out = format_json("x", "hello", ["hello"], True)
    assert json.loads(out)["truncated"] is True
