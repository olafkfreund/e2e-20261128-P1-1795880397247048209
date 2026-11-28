# AC#3: main and python -m wordfreq read from sys.stdin by default and return 0 or 2.
# Subtask: running `python -m wordfreq` as a subprocess reads stdin, prints sorted TSV,
# and exits 2 on a missing file.
import io
import os
import subprocess
import sys

import wordfreq
from wordfreq.cli import main

SAMPLE_TEXT = "the cat and the dog and the bird\n"

# Directory that contains the `wordfreq` package, so the subprocess can import it
# regardless of the working directory the test runner was started from.
PACKAGE_PARENT = os.path.dirname(os.path.dirname(os.path.abspath(wordfreq.__file__)))


def _run_module(args, stdin_text=None):
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *args],
        input=stdin_text,
        capture_output=True,
        text=True,
        timeout=30,
        cwd=PACKAGE_PARENT,
    )


def test_main_reads_stdin_by_default_returns_zero(monkeypatch):
    monkeypatch.setattr(sys, "stdin", io.StringIO(SAMPLE_TEXT))
    assert main([]) == 0


def test_main_missing_file_returns_two(tmp_path):
    missing = tmp_path / "missing.txt"
    assert main([str(missing)]) == 2


def test_python_m_wordfreq_reads_stdin_returns_zero():
    result = _run_module([], stdin_text=SAMPLE_TEXT)
    assert result.returncode == 0


def test_python_m_wordfreq_prints_tsv_rows_with_two_fields():
    result = _run_module([], stdin_text=SAMPLE_TEXT)
    rows = [line for line in result.stdout.splitlines() if line]
    assert rows
    for row in rows:
        fields = row.split("\t")
        assert len(fields) == 2
        assert fields[1].isdigit()


def test_python_m_wordfreq_output_is_sorted_by_count_descending():
    result = _run_module([], stdin_text=SAMPLE_TEXT)
    rows = [line.split("\t") for line in result.stdout.splitlines() if line]
    counts = [int(fields[1]) for fields in rows]
    assert counts == sorted(counts, reverse=True)


def test_python_m_wordfreq_missing_file_returns_two(tmp_path):
    missing = tmp_path / "missing.txt"
    result = _run_module([str(missing)])
    assert result.returncode == 2
