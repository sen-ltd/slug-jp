"""Command-line entry point for slug-jp.

Exit codes:
  0 — slug was produced successfully.
  1 — input was valid but produced an empty slug (no sluggable content).
  2 — bad args / invalid options.
"""
from __future__ import annotations

import argparse
import sys
from typing import List

from .formatters import format_json, format_plain
from .slugger import SlugOptions, slugify_tokens


def _positive_int(raw: str) -> int:
    try:
        value = int(raw)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"invalid integer {raw!r}") from exc
    if value <= 0:
        raise argparse.ArgumentTypeError("must be positive")
    return value


def _separator(raw: str) -> str:
    if len(raw) != 1:
        raise argparse.ArgumentTypeError("separator must be exactly one character")
    if raw.isalnum():
        raise argparse.ArgumentTypeError("separator must be non-alphanumeric")
    return raw


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="slug-jp",
        description=(
            "Generate URL-safe slugs from mixed Japanese + ASCII text. "
            "Uses pykakasi Hepburn romanization so 東京タワー becomes "
            "tokyo-tawa, not an empty string or pinyin."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  slug-jp '東京タワー'\n"
            "  slug-jp '2026年の予算会議' --format json\n"
            "  echo '日本語入力' | slug-jp -\n"
            "  slug-jp 'Hello 世界!' --separator _\n"
        ),
    )
    p.add_argument(
        "input",
        help="Text to sluggify, or - to read from stdin.",
    )
    p.add_argument(
        "--max-length",
        type=_positive_int,
        default=80,
        help="Maximum slug length; truncated at a word boundary (default: 80).",
    )
    p.add_argument(
        "--separator",
        type=_separator,
        default="-",
        help="Character used to join tokens (default: -).",
    )
    lower_group = p.add_mutually_exclusive_group()
    lower_group.add_argument(
        "--lower",
        dest="lower",
        action="store_true",
        default=True,
        help="Lowercase the slug (default).",
    )
    lower_group.add_argument(
        "--no-lower",
        dest="lower",
        action="store_false",
        help="Preserve input case.",
    )
    p.add_argument(
        "--keep-punctuation",
        action="store_true",
        help="Preserve original hyphens and underscores as separators.",
    )
    p.add_argument(
        "--format",
        choices=("plain", "json"),
        default="plain",
        help="Output format (default: plain).",
    )
    return p


def _resolve_input(argv_input: str) -> str:
    if argv_input == "-":
        return sys.stdin.read().rstrip("\n")
    return argv_input


def main(argv: List[str] | None = None) -> int:
    parser = build_parser()
    # argparse raises SystemExit on --help (code 0) and on bad args
    # (code 2). We let it propagate so the shell gets the right exit
    # code and tests can assert on it directly with pytest.raises.
    args = parser.parse_args(argv)

    options = SlugOptions(
        max_length=args.max_length,
        separator=args.separator,
        lower=args.lower,
        keep_punctuation=args.keep_punctuation,
    )

    text = _resolve_input(args.input)

    # Import lazily so `slug-jp --help` doesn't load the pykakasi dict.
    from .converter import to_romaji_tokens

    tokens = to_romaji_tokens(text)
    slug, truncated = slugify_tokens(tokens, options)

    if args.format == "json":
        print(format_json(text, slug, tokens, truncated))
    else:
        print(format_plain(slug))

    return 0 if slug else 1
