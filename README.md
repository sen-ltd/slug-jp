# slug-jp

A **Japanese-aware URL slug generator** as a small Python CLI. Converts mixed
Japanese + ASCII text into clean, URL-safe slugs using
[pykakasi](https://codeberg.org/miurahr/pykakasi) for Hepburn romanization.

```sh
slug-jp "東京タワー"
# tokyo-tawa

slug-jp "2026年の予算会議"
# 2026-nen-no-yosan-kaigi

slug-jp "Hello 世界!"
# hello-sekai
```

## Why

Most general-purpose slug libraries do the wrong thing with Japanese:

| Library            | Input      | Output              | Verdict |
|--------------------|------------|---------------------|---------|
| `python-slugify`   | 東京タワー | `""`                | lost    |
| `django.utils.text.slugify` | 東京タワー | `""`         | lost    |
| `transliterate`    | 東京タワー | `dong-jing-ta-wa`   | pinyin! |
| **`slug-jp`**      | 東京タワー | `tokyo-tawa`        | ok      |

If you host Japanese content on URLs you want actual Hepburn romaji, not
silent-drop or accidental Chinese pinyin. `slug-jp` is 6 files of Python on
top of pykakasi. No MeCab, no UniDic, no 300 MB container.

## Install

```sh
pip install slug-jp       # from source for now
```

Or run the Docker image (no Python on the host required):

```sh
docker build -t slug-jp .
docker run --rm slug-jp "東京タワー"
```

## Usage

```
slug-jp [INPUT | -] [options]

Options:
  --max-length N       Maximum slug length, truncated at a word boundary (default: 80)
  --separator CHAR     Character used to join tokens (default: -)
  --lower / --no-lower Lowercase the slug (default on)
  --keep-punctuation   Preserve hyphens and underscores from the input
  --format plain|json  Output format (default: plain)
```

Pass `-` as the input to read from stdin:

```sh
echo "日本語入力" | slug-jp -
# nihongonyuryoku
```

JSON output when you want the tokens too:

```sh
slug-jp "2026年の予算会議" --format json
# {"input":"2026年の予算会議","slug":"2026-nen-no-yosan-kaigi","tokens":["2026","nen","no","yosan","kaigi"],"truncated":false}
```

Exit codes:

- `0` — slug produced successfully
- `1` — input was valid but produced an empty slug (all input was non-sluggable punctuation)
- `2` — bad arguments

## How it works

Six steps, all of them small:

1. **NFKC normalization** so full-width `ＡＢＣ` collapses to `ABC`, full-width digits collapse to ASCII digits, and weird ligatures pykakasi was not trained on get flattened.
2. **Pykakasi conversion** into `(orig, hepburn)` segments. Kanji, hiragana, and katakana all go through the same dictionary.
3. **Consecutive-duplicate dedup**, because pykakasi occasionally echoes the same segment twice when it's surrounded by non-CJK glyphs (emoji wrapping is the usual culprit).
4. **Long-vowel collapse** — `ou` → `o`, `aa` → `a`, and so on. pykakasi spells 東京 as `toukyou`, but URL Hepburn convention drops the macrons (see road signs, passport Romanization).
5. **Shape** — lowercase, replace any run of non-`[A-Za-z0-9]` with the separator, strip leading/trailing separators.
6. **Word-boundary truncation** — if we overflow `--max-length`, walk backward to the previous separator. Never slice mid-token.

That's it. Full source is ~150 lines in `src/slug_jp/`.

## Development

```sh
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
```

There are 67 tests. Run them in Docker if you prefer:

```sh
docker build -t slug-jp .
docker run --rm --entrypoint pytest slug-jp -q
```

## Known limits

- **Rare characters and proper nouns.** Pykakasi ships a small dictionary, so unusual names or ultra-modern slang may misread. For mainstream content (blog post titles, product names, meeting subjects) it is good enough — see the companion article for details.
- **Person names are ambiguous.** `田中太郎` comes out as `tanakatarou` → `tanakataro`. Whether that should be `tanaka-taro` depends on whether the first-name/last-name boundary matters to you; slug-jp does not try to guess.
- **Modern vs historical kana.** Historical kana like ゐ / ゑ are mapped to their modern equivalents, which is the sensible default for URLs but not always the scholarly one.
- **No MeCab.** That is the whole point — pykakasi is pure Python and ships a ~7 MB bundled dictionary. If you need part-of-speech-aware boundaries, grab a bigger tool.

## License

MIT. See `LICENSE`.

<!-- sen-publish:links -->
## Links

- 📝 dev.to: https://dev.to/sendotltd/slugifying-japanese-urls-is-harder-than-you-think-i-built-a-focused-cli-386l
<!-- /sen-publish:links -->
