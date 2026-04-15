"""End-to-end CLI tests — exercises arg parsing, exit codes, stdin."""
from __future__ import annotations

import io
import json

import pytest

from slug_jp.cli import main


def run(argv, stdin_text: str | None = None, capsys=None, monkeypatch=None):
    if stdin_text is not None:
        monkeypatch.setattr("sys.stdin", io.StringIO(stdin_text))
    code = main(argv)
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def test_help_exits_zero(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--help"])
    assert exc.value.code == 0


def test_basic_japanese_input(capsys):
    code = main(["東京タワー"])
    out = capsys.readouterr().out.strip()
    assert code == 0
    assert out == "tokyo-tawa"


def test_mixed_input(capsys):
    code = main(["Hello 世界!"])
    out = capsys.readouterr().out.strip()
    assert code == 0
    assert out == "hello-sekai"


def test_number_plus_kanji(capsys):
    code = main(["2026年の予算会議"])
    out = capsys.readouterr().out.strip()
    assert code == 0
    assert out == "2026-nen-no-yosan-kaigi"


def test_already_sluggy_ascii_input(capsys):
    code = main(["Already-A-Slug"])
    out = capsys.readouterr().out.strip()
    assert code == 0
    assert out == "already-a-slug"


def test_empty_slug_exit_code_one(capsys):
    code = main(["!!!***@@@"])
    out = capsys.readouterr().out
    assert code == 1
    # plain format still prints (an empty line)
    assert out == "\n"


def test_all_whitespace_input_exit_one(capsys):
    code = main(["   "])
    assert code == 1


def test_json_format(capsys):
    code = main(["東京タワー", "--format", "json"])
    out = capsys.readouterr().out
    assert code == 0
    payload = json.loads(out)
    assert payload["slug"] == "tokyo-tawa"
    assert payload["input"] == "東京タワー"
    assert payload["tokens"]  # non-empty
    assert payload["truncated"] is False


def test_json_format_truncated(capsys):
    code = main(["日本語入力テストのためのとても長い文章", "--format", "json", "--max-length", "10"])
    out = capsys.readouterr().out
    assert code == 0
    payload = json.loads(out)
    assert payload["truncated"] is True
    assert len(payload["slug"]) <= 10


def test_custom_separator(capsys):
    code = main(["Hello 世界", "--separator", "_"])
    out = capsys.readouterr().out.strip()
    assert code == 0
    assert out == "hello_sekai"


def test_no_lower(capsys):
    code = main(["Hello", "--no-lower"])
    out = capsys.readouterr().out.strip()
    assert code == 0
    assert out == "Hello"


def test_keep_punctuation(capsys):
    code = main(["Already_Under_Score", "--keep-punctuation"])
    out = capsys.readouterr().out.strip()
    assert code == 0
    assert out == "already-under-score"


def test_max_length_word_boundary(capsys):
    code = main(["hello world this is long", "--max-length", "15"])
    out = capsys.readouterr().out.strip()
    assert code == 0
    assert len(out) <= 15
    assert not out.endswith("-")


def test_stdin_mode(capsys, monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO("日本語入力\n"))
    code = main(["-"])
    out = capsys.readouterr().out.strip()
    assert code == 0
    assert out  # non-empty
    assert all(c.isalnum() or c == "-" for c in out)


def test_bad_separator_multi_char_exits_two(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["hello", "--separator", "--"])
    assert exc.value.code == 2


def test_bad_separator_alphanumeric_exits_two(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["hello", "--separator", "a"])
    assert exc.value.code == 2


def test_negative_max_length_exits_two(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["hello", "--max-length", "-5"])
    assert exc.value.code == 2


def test_zero_max_length_exits_two(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["hello", "--max-length", "0"])
    assert exc.value.code == 2


def test_full_width_ascii_normalized(capsys):
    code = main(["ＡＢＣ"])
    out = capsys.readouterr().out.strip()
    assert code == 0
    assert out == "abc"


def test_historical_kana(capsys):
    code = main(["ゐゑ"])
    out = capsys.readouterr().out.strip()
    assert code == 0
    assert out  # produces something
