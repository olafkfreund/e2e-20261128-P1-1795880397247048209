# AC#3: main reads stdin by default, honors flags, final newline on TSV and --json output
#
# Subtask main-stdin-flags-output-py: verify main reads stdin by default and with '-',
# honors --case-sensitive/--top/--min-len/--json, and terminates TSV/JSON output with
# a newline (nothing is printed for an empty TSV result).

import io
import json
import sys

import pytest

from wordfreq.cli import main


def _feed_stdin(monkeypatch, text):
    monkeypatch.setattr(sys, "stdin", io.StringIO(text))


def _tsv_rows(output):
    return [line.split("\t") for line in output.splitlines() if line]


def test_main_default_reads_stdin_outputs_tsv_counts(monkeypatch, capsys):
    _feed_stdin(monkeypatch, "the cat the\n")

    main([])

    assert capsys.readouterr().out == "the\t2\ncat\t1\n"


def test_main_dash_argument_reads_stdin_outputs_tsv_counts(monkeypatch, capsys):
    _feed_stdin(monkeypatch, "the cat the\n")

    main(["-"])

    assert capsys.readouterr().out == "the\t2\ncat\t1\n"


def test_main_default_folds_case_counts_as_one_word(monkeypatch, capsys):
    _feed_stdin(monkeypatch, "The the THE\n")

    main([])

    assert capsys.readouterr().out == "the\t3\n"


def test_main_case_sensitive_flag_keeps_case_distinct(monkeypatch, capsys):
    _feed_stdin(monkeypatch, "The the\n")

    main(["--case-sensitive"])

    words = {row[0] for row in _tsv_rows(capsys.readouterr().out)}
    assert words == {"The", "the"}


def test_main_top_flag_limits_output_rows(monkeypatch, capsys):
    _feed_stdin(monkeypatch, "a a a b b c\n")

    main(["--top", "2"])

    rows = _tsv_rows(capsys.readouterr().out)
    assert [row[0] for row in rows] == ["a", "b"]


def test_main_min_len_flag_filters_short_words(monkeypatch, capsys):
    _feed_stdin(monkeypatch, "a an the cat\n")

    main(["--min-len", "3"])

    words = {row[0] for row in _tsv_rows(capsys.readouterr().out)}
    assert words == {"the", "cat"}


def test_main_tsv_output_ends_with_single_newline(monkeypatch, capsys):
    _feed_stdin(monkeypatch, "the cat\n")

    main([])

    out = capsys.readouterr().out
    assert out.endswith("\n") and not out.endswith("\n\n")


def test_main_json_flag_output_ends_with_newline(monkeypatch, capsys):
    _feed_stdin(monkeypatch, "the cat the\n")

    main(["--json"])

    out = capsys.readouterr().out
    assert out.endswith("\n")


def test_main_json_flag_output_is_valid_json(monkeypatch, capsys):
    _feed_stdin(monkeypatch, "the cat the\n")

    main(["--json"])

    assert json.loads(capsys.readouterr().out) is not None


def test_main_empty_stdin_tsv_prints_nothing(monkeypatch, capsys):
    _feed_stdin(monkeypatch, "")

    main([])

    assert capsys.readouterr().out == ""
