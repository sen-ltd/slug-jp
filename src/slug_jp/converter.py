"""Pykakasi wrapper.

Takes a string of mixed Japanese + ASCII and returns a list of romanized
tokens. This is the only module that touches pykakasi. Keeping it isolated
means the slugger can be tested without the dictionary, and swapping to
another romanizer later would only change this file.
"""
from __future__ import annotations

import unicodedata
from typing import List

import pykakasi

# pykakasi's kakasi() object is cheap to construct but not free — one
# dictionary load per process is enough.
_KKS = pykakasi.kakasi()


def _collapse_long_vowels(s: str) -> str:
    """Collapse doubled vowels produced by Hepburn long marks.

    pykakasi spells long vowels as doubled Latin letters:
        東京 → toukyou, タワー → tawaa, 学校 → gakkou.

    URLs can't carry macrons (tōkyō) and readers still recognize the
    collapsed form, so we map ``ou``/``oo``/``uu``/``aa``/``ii``/``ee``
    back to the single vowel. This is sometimes called "passport" or
    "URL" Hepburn — the same convention used on Japanese road signs.

    The collapse is applied once, left-to-right, and only between two
    identical (or ``o``/``u`` paired) vowels. It never crosses a
    consonant boundary so unrelated pairs like the ``ee`` in ``free``
    are left alone if the input was ASCII... which it is, because this
    function runs on the pykakasi output, not the raw input.
    """
    if not s:
        return s
    out: List[str] = []
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        nxt = s[i + 1] if i + 1 < n else ""
        # ou → o (most common: 東京 toukyou → tokyo)
        if ch == "o" and nxt == "u":
            out.append("o")
            i += 2
            continue
        # Doubled identical vowels → single
        if ch in "aiueo" and nxt == ch:
            out.append(ch)
            i += 2
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def normalize(text: str) -> str:
    """Apply NFKC so full-width ASCII collapses to half-width.

    This runs before pykakasi so that ``ＡＢＣ`` turns into ``ABC`` and
    the dictionary never has to know about full-width Latin. It also
    handles full-width digits, Japanese circled numerals, and the
    ligatures pykakasi is not built to romanize.
    """
    return unicodedata.normalize("NFKC", text)


def to_romaji_tokens(text: str) -> List[str]:
    """Convert mixed Japanese + ASCII text into a list of romaji tokens.

    One token per "segment" pykakasi identifies, which is roughly a word
    or a run of non-Japanese characters. Consecutive identical segments
    are deduplicated (pykakasi occasionally repeats tokens when the
    input is surrounded by non-Japanese glyphs such as emoji).

    Long-vowel collapse (``ou`` → ``o``) is applied per token so the
    downstream slugger can treat every token as flat ASCII-ish text.

    Returns an empty list if the input is empty or whitespace.
    """
    if not text or not text.strip():
        return []

    normalized = normalize(text)
    raw = _KKS.convert(normalized)

    tokens: List[str] = []
    last_orig: str | None = None
    for piece in raw:
        orig = piece.get("orig", "")
        hepburn = piece.get("hepburn", "")
        if not hepburn:
            continue
        # Drop pykakasi's emoji-echo artifact: the same "orig" appearing
        # twice in a row when the original was wrapped in non-CJK glyphs.
        if orig and orig == last_orig:
            continue
        last_orig = orig
        tokens.append(_collapse_long_vowels(hepburn))
    return tokens
