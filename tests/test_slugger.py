"""Pure tests for the token-to-slug pipeline. No pykakasi needed."""
from __future__ import annotations

import pytest

from slug_jp.slugger import SlugOptions, slugify_tokens


def test_empty_token_list():
    assert slugify_tokens([]) == ("", False)


def test_single_token():
    assert slugify_tokens(["hello"]) == ("hello", False)


def test_multiple_tokens_default_separator():
    assert slugify_tokens(["tokyo", "tawa"]) == ("tokyo-tawa", False)


def test_lowercased_by_default():
    assert slugify_tokens(["Hello", "World"]) == ("hello-world", False)


def test_no_lower_option():
    slug, _ = slugify_tokens(["Hello", "World"], SlugOptions(lower=False))
    assert slug == "Hello-World"


def test_punctuation_inside_tokens_becomes_separator():
    # A token like "Hello " should collapse trailing space/punctuation.
    slug, _ = slugify_tokens(["Hello ", "sekai", "!"])
    assert slug == "hello-sekai"


def test_leading_and_trailing_separators_stripped():
    slug, _ = slugify_tokens(["!!!", "hello", "!!!"])
    assert slug == "hello"


def test_all_punctuation_tokens_yield_empty_slug():
    slug, truncated = slugify_tokens(["!", "!!!", "***"])
    assert slug == ""
    assert truncated is False


def test_custom_separator_underscore():
    slug, _ = slugify_tokens(["tokyo", "tawa"], SlugOptions(separator="_"))
    assert slug == "tokyo_tawa"


def test_custom_separator_dot():
    slug, _ = slugify_tokens(["a", "b", "c"], SlugOptions(separator="."))
    assert slug == "a.b.c"


def test_separator_must_be_one_character():
    with pytest.raises(ValueError):
        SlugOptions(separator="--")


def test_separator_cannot_be_alphanumeric():
    with pytest.raises(ValueError):
        SlugOptions(separator="x")


def test_max_length_must_be_positive():
    with pytest.raises(ValueError):
        SlugOptions(max_length=0)


def test_truncation_at_word_boundary():
    slug, truncated = slugify_tokens(
        ["hello", "world", "this", "is", "long"],
        SlugOptions(max_length=15),
    )
    assert slug == "hello-world"
    assert truncated is True


def test_truncation_not_needed_when_short():
    slug, truncated = slugify_tokens(["hi"], SlugOptions(max_length=80))
    assert slug == "hi"
    assert truncated is False


def test_truncation_hard_cut_when_single_token_too_long():
    # No separator in the window, so we hard-cut.
    slug, truncated = slugify_tokens(
        ["supercalifragilisticexpialidocious"],
        SlugOptions(max_length=10),
    )
    assert slug == "supercalif"
    assert truncated is True


def test_truncation_exact_boundary():
    slug, truncated = slugify_tokens(["abc", "def"], SlugOptions(max_length=7))
    assert slug == "abc-def"
    assert truncated is False


def test_keep_punctuation_promotes_underscore_to_separator():
    slug, _ = slugify_tokens(["under_score"], SlugOptions(keep_punctuation=True))
    assert slug == "under-score"


def test_keep_punctuation_preserves_hyphen():
    slug, _ = slugify_tokens(["a-b-c"], SlugOptions(keep_punctuation=True))
    assert slug == "a-b-c"


def test_without_keep_punctuation_hyphens_still_work():
    # Hyphens in the raw token become the default separator regardless,
    # because re.sub maps any non-alnum to the separator.
    slug, _ = slugify_tokens(["a-b-c"])
    assert slug == "a-b-c"


def test_numbers_pass_through():
    slug, _ = slugify_tokens(["2026", "nen"])
    assert slug == "2026-nen"


def test_runs_of_punctuation_collapse():
    slug, _ = slugify_tokens(["a", "!!!!", "b"])
    assert slug == "a-b"


def test_unicode_letters_stripped_not_preserved():
    # Any non-ASCII letter in a token (e.g. a stray accent) should be
    # replaced by a separator — we're aiming for URL-safe ASCII.
    slug, _ = slugify_tokens(["café"])
    assert slug == "caf"


def test_full_pipeline_realistic_example():
    slug, _ = slugify_tokens(
        ["2026", "nen", "no", "yosan", "kaigi"],
        SlugOptions(max_length=80),
    )
    assert slug == "2026-nen-no-yosan-kaigi"


def test_truncation_with_custom_separator():
    slug, truncated = slugify_tokens(
        ["one", "two", "three", "four"],
        SlugOptions(max_length=10, separator="_"),
    )
    assert slug == "one_two"
    assert truncated is True


def test_no_lower_with_mixed_case():
    slug, _ = slugify_tokens(["MixedCase", "tokens"], SlugOptions(lower=False))
    assert slug == "MixedCase-tokens"
