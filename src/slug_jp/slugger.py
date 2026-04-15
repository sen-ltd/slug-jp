"""Pure token-to-slug logic.

Takes a list of romanized tokens (from converter.to_romaji_tokens) plus
options and returns the final slug string. Importing this module does
not pull pykakasi — tests for slug shaping can stay fast.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class SlugOptions:
    """Shape options for the slug."""

    max_length: int = 80
    separator: str = "-"
    lower: bool = True
    keep_punctuation: bool = False

    def __post_init__(self) -> None:
        if self.max_length <= 0:
            raise ValueError("max_length must be positive")
        if len(self.separator) != 1:
            raise ValueError("separator must be exactly one character")
        if self.separator.isalnum():
            raise ValueError("separator must be non-alphanumeric")


def _truncate_at_word_boundary(slug: str, max_length: int, separator: str) -> tuple[str, bool]:
    """Truncate ``slug`` to at most ``max_length`` characters.

    We never slice through a word. If the cut point lands mid-token we
    walk backwards to the previous separator. If the first token is
    already longer than ``max_length`` we fall back to a hard cut — a
    hard cut is better than returning an empty slug.

    Returns ``(truncated_slug, was_truncated)``.
    """
    if len(slug) <= max_length:
        return slug, False
    window = slug[:max_length]
    last_sep = window.rfind(separator)
    if last_sep > 0:
        return window[:last_sep], True
    return window, True


def slugify_tokens(tokens: list[str], options: SlugOptions | None = None) -> tuple[str, bool]:
    """Turn romanized tokens into a slug.

    Steps:
      1. Join tokens with the separator.
      2. Optionally lowercase.
      3. When ``keep_punctuation`` is set, preserve existing ``-`` and
         ``_`` from the input by promoting them to the separator.
      4. Replace any run of non-alphanumeric characters with a single
         separator.
      5. Strip leading/trailing separators.
      6. Truncate at the word boundary if needed.

    Returns ``(slug, was_truncated)``. An empty slug is legitimate
    output — the CLI interprets it as exit code 1.
    """
    opts = options or SlugOptions()
    sep = opts.separator

    if not tokens:
        return "", False

    joined = sep.join(tokens)

    if opts.lower:
        joined = joined.lower()

    if opts.keep_punctuation:
        # Existing hyphens/underscores become separators too; otherwise
        # they'd be treated like any other punctuation and collapsed.
        joined = joined.replace("_", sep)
        # (hyphens are already the separator by default, but if someone
        # customized the separator this keeps the intent.)
        if sep != "-":
            joined = joined.replace("-", sep)

    # Collapse any run of non [a-z0-9] (case matters only when lower=False
    # but the regex is correct in either case because \w would include
    # unicode letters; we want strict ASCII safety for URLs).
    cleaned = re.sub(r"[^A-Za-z0-9]+", sep, joined)

    # Strip leading/trailing separators.
    cleaned = cleaned.strip(sep)

    if not cleaned:
        return "", False

    return _truncate_at_word_boundary(cleaned, opts.max_length, sep)


def slugify(text: str, options: SlugOptions | None = None) -> str:
    """End-to-end convenience helper.

    Importing this function pulls pykakasi through converter. Tests
    that don't need the dictionary should import ``slugify_tokens``
    directly.
    """
    from .converter import to_romaji_tokens

    tokens = to_romaji_tokens(text)
    slug, _ = slugify_tokens(tokens, options)
    return slug
