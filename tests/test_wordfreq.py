"""Unit and CLI tests for the wordfreq package."""

from __future__ import annotations

import io
import json
import subprocess
import sys
from pathlib import Path

import pytest

from wordfreq.cli import count_words, format_table, main

REPO_ROOT = Path(__file__).resolve().parent.parent


def _run_module(*args: str, stdin: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *args],
        input=stdin,
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
        check=False,
    )


# --- count_words -----------------------------------------------------------


def test_count_words_basic_ranking() -> None:
    text = "Apple banana apple, cherry! Banana apple."
    assert count_words(text) == [("apple", 3), ("banana", 2), ("cherry", 1)]


def test_count_words_breaks_ties_alphabetically() -> None:
    text = "pear fig apple fig pear kiwi"
    assert count_words(text) == [
        ("fig", 2),
        ("pear", 2),
        ("apple", 1),
        ("kiwi", 1),
    ]


def test_count_words_tie_order_ignores_input_order() -> None:
    assert count_words("c b a") == [("a", 1), ("b", 1), ("c", 1)]
    assert count_words("a b c") == [("a", 1), ("b", 1), ("c", 1)]


def test_count_words_lowercases_by_default() -> None:
    assert count_words("Hello HELLO hello") == [("hello", 3)]


def test_count_words_preserves_case_when_ignore_case_false() -> None:
    assert count_words("Apple apple APPLE apple", ignore_case=False) == [
        ("apple", 2),
        ("APPLE", 1),
        ("Apple", 1),
    ]


def test_count_words_only_counts_ascii_alphanumeric_runs() -> None:
    text = "don't re-run co2 café"
    assert count_words(text) == [
        ("caf", 1),
        ("co2", 1),
        ("don", 1),
        ("re", 1),
        ("run", 1),
        ("t", 1),
    ]


def test_count_words_min_len_filters_short_words() -> None:
    assert count_words("a an the an", min_len=2) == [("an", 2), ("the", 1)]


def test_count_words_top_limits_results() -> None:
    assert count_words("a a b b c", top=2) == [("a", 2), ("b", 2)]


def test_count_words_top_zero_returns_empty() -> None:
    assert count_words("a b", top=0) == []


def test_count_words_empty_text_returns_empty() -> None:
    assert count_words("") == []


@pytest.mark.parametrize("min_len", [0, -1])
def test_count_words_rejects_min_len_below_one(min_len: int) -> None:
    with pytest.raises(ValueError, match=r"^min_len must be >= 1$"):
        count_words("a", min_len=min_len)


def test_count_words_rejects_negative_top() -> None:
    with pytest.raises(ValueError, match=r"^top must be >= 0$"):
        count_words("a", top=-1)


# --- format_table ----------------------------------------------------------


def test_format_table_tsv() -> None:
    assert format_table([("apple", 3), ("banana", 2)]) == "apple\t3\nbanana\t2"


def test_format_table_empty_returns_empty_string() -> None:
    assert format_table([]) == ""


def test_format_table_has_no_trailing_newline() -> None:
    assert not format_table([("a", 1)]).endswith("\n")


# --- main: file input and flags --------------------------------------------


def test_cli_top_and_min_len(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("to be or not to be that is the question", encoding="utf-8")
    rc = main([str(sample), "--min-len", "3", "--top", "2"])
    assert rc == 0
    out = capsys.readouterr().out
    assert out.strip().splitlines() == ["not\t1", "question\t1"]


def test_cli_tie_breaking_is_alphabetical(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "ties.txt"
    sample.write_text("zebra mango apple", encoding="utf-8")
    assert main([str(sample)]) == 0
    assert capsys.readouterr().out == "apple\t1\nmango\t1\nzebra\t1\n"


def test_cli_lowercases_by_default(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("Apple apple APPLE"))
    assert main([]) == 0
    assert capsys.readouterr().out == "apple\t3\n"


def test_cli_case_sensitive_preserves_case(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("Apple apple APPLE"))
    assert main(["--case-sensitive"]) == 0
    assert capsys.readouterr().out == "APPLE\t1\nApple\t1\napple\t1\n"


# --- main: stdin -----------------------------------------------------------


def test_cli_reads_stdin_by_default(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("b a a\n"))
    assert main([]) == 0
    assert capsys.readouterr().out == "a\t2\nb\t1\n"


def test_cli_dash_path_reads_stdin(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("x y x"))
    assert main(["-"]) == 0
    assert capsys.readouterr().out == "x\t2\ny\t1\n"


# --- main: output termination ----------------------------------------------


def test_cli_tsv_output_ends_with_single_newline(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("a b b"))
    assert main([]) == 0
    assert capsys.readouterr().out == "b\t2\na\t1\n"


def test_cli_empty_tsv_output_writes_nothing(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("!!! ???"))
    assert main([]) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_cli_json_output_ends_with_single_newline(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("b a b"))
    assert main(["--json"]) == 0
    out = capsys.readouterr().out
    assert out.endswith("\n")
    assert not out.endswith("\n\n")
    assert json.loads(out) == [
        {"word": "b", "count": 2},
        {"word": "a", "count": 1},
    ]


def test_cli_json_empty_input_prints_empty_array(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO(""))
    assert main(["--json"]) == 0
    assert capsys.readouterr().out == "[]\n"


# --- main: argument validation and exit codes ------------------------------


def test_cli_top_zero_succeeds_with_no_rows(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("a b"))
    assert main(["--top", "0"]) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


@pytest.mark.parametrize(
    "args",
    [
        ["--top", "-1"],
        ["--min-len", "0"],
        ["--min-len", "-2"],
        ["--top", "abc"],
        ["--min-len", "x"],
    ],
)
def test_cli_invalid_arguments_exit_2_with_stderr(
    args: list[str],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("a"))
    assert main(args) == 2
    captured = capsys.readouterr()
    assert captured.err
    assert captured.out == ""


def test_cli_missing_file_exits_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    missing = tmp_path / "does-not-exist.txt"
    assert main([str(missing)]) == 2
    captured = capsys.readouterr()
    assert captured.err
    assert captured.out == ""


def test_cli_undecodable_file_exits_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    binary = tmp_path / "binary.txt"
    binary.write_bytes(b"\xff\xfe\xfd")
    assert main([str(binary)]) == 2
    assert capsys.readouterr().err


# --- python -m wordfreq ----------------------------------------------------


def test_python_m_wordfreq_reads_stdin_by_default() -> None:
    result = _run_module(stdin="b a b\n")
    assert result.returncode == 0
    assert result.stdout == "b\t2\na\t1\n"
    assert result.stderr == ""


def test_python_m_wordfreq_reads_file_with_json_flag(tmp_path: Path) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("Hello hello HELLO world", encoding="utf-8")
    result = _run_module(str(sample), "--json")
    assert result.returncode == 0
    assert result.stdout.endswith("\n")
    assert json.loads(result.stdout) == [
        {"word": "hello", "count": 3},
        {"word": "world", "count": 1},
    ]


def test_python_m_wordfreq_case_sensitive_flag(tmp_path: Path) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("Apple apple", encoding="utf-8")
    result = _run_module(str(sample), "--case-sensitive")
    assert result.returncode == 0
    assert result.stdout == "Apple\t1\napple\t1\n"


def test_python_m_wordfreq_negative_top_exits_2() -> None:
    result = _run_module("--top", "-1", stdin="a")
    assert result.returncode == 2
    assert result.stderr


def test_python_m_wordfreq_missing_file_exits_2(tmp_path: Path) -> None:
    result = _run_module(str(tmp_path / "nope.txt"))
    assert result.returncode == 2
    assert result.stderr
    assert result.stdout == ""
