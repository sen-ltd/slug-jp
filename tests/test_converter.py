"""Tests for the pykakasi wrapper. These actually hit the dictionary,
so they're the slowest tests in the suite — kept deliberately small."""
from __future__ import annotations

from slug_jp.converter import _collapse_long_vowels, normalize, to_romaji_tokens


def test_empty_string_returns_no_tokens():
    assert to_romaji_tokens("") == []


def test_whitespace_only_returns_no_tokens():
    assert to_romaji_tokens("   \n\t") == []


def test_pure_kanji_produces_hepburn():
    tokens = to_romaji_tokens("東京")
    assert "tokyo" in [t.lower() for t in tokens]


def test_katakana_long_mark_collapses():
    # タワー → "tawaa" from pykakasi, collapses to "tawa".
    tokens = to_romaji_tokens("タワー")
    assert tokens == ["tawa"]


def test_mixed_japanese_and_ascii():
    tokens = to_romaji_tokens("Hello 世界")
    joined = "".join(tokens).lower()
    assert "hello" in joined and "sekai" in joined


def test_numbers_pass_through():
    tokens = to_romaji_tokens("2026年度")
    assert "2026" in tokens
    # 年度 → nendo (not nen-do)
    assert any("nendo" in t for t in tokens)


def test_nfkc_normalizes_fullwidth_ascii():
    # ＡＢＣ should normalize to ABC before pykakasi sees it.
    tokens = to_romaji_tokens("ＡＢＣ")
    assert tokens == ["ABC"]


def test_emoji_deduplication():
    # pykakasi repeats the inner token once per surrounding emoji glyph.
    # The converter dedupes consecutive identical origs.
    tokens = to_romaji_tokens("🎉祝🎉")
    assert tokens == ["shuku"]


def test_long_vowel_collapse_ou_to_o():
    assert _collapse_long_vowels("toukyou") == "tokyo"


def test_long_vowel_collapse_aa_to_a():
    assert _collapse_long_vowels("tawaa") == "tawa"


def test_long_vowel_collapse_uu_to_u():
    assert _collapse_long_vowels("suujiruu") == "sujiru"


def test_long_vowel_collapse_preserves_single_vowels():
    assert _collapse_long_vowels("sakura") == "sakura"


def test_long_vowel_collapse_empty():
    assert _collapse_long_vowels("") == ""


def test_normalize_fullwidth_digits():
    assert normalize("２０２６") == "2026"


def test_normalize_keeps_kana():
    assert normalize("さくら") == "さくら"


def test_historical_kana_still_converts():
    # ゐ / ゑ are historical kana. pykakasi gives "i" / "e".
    tokens = to_romaji_tokens("ゐゑ")
    assert tokens  # something non-empty
    assert all(c.isalpha() for c in "".join(tokens))
