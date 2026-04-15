"""Output formatters for the CLI."""
from __future__ import annotations

import json
from typing import List


def format_plain(slug: str) -> str:
    """Return just the slug. An empty slug is an empty string."""
    return slug


def format_json(input_text: str, slug: str, tokens: List[str], truncated: bool) -> str:
    """JSON one-liner with everything the caller might want to inspect."""
    return json.dumps(
        {
            "input": input_text,
            "slug": slug,
            "tokens": tokens,
            "truncated": truncated,
        },
        ensure_ascii=False,
    )
