# Criterion (AC#4): pytest -q passes across tests/test_wordfreq.py
# Subtask wordfreq-suite-passes-py: verify the CLI end to end via main with a
# file path, --json and combined flags, matching the suite behaviour in
# tests/test_wordfreq.py.
import json

import pytest

from wordfreq.cli import main


@pytest.fixture
def sample_file(tmp_path):
    path = tmp_path / "sample.txt"
    path.write_text(
        "the quick brown fox jumps over the lazy dog the end\n",
        encoding="utf-8",
    )
    return path


def test_main_with_file_path_returns_zero(sample_file):
    exit_code = main([str(sample_file)])
    assert exit_code == 0


def test_main_with_file_path_prints_output(sample_file, capsys):
    main([str(sample_file)])
    out = capsys.readouterr().out
    assert out.strip() != ""


def test_main_with_json_flag_prints_valid_json(sample_file, capsys):
    main([str(sample_file), "--json"])
    out = capsys.readouterr().out
    data = json.loads(out)
    assert isinstance(data, (dict, list))


@pytest.mark.parametrize(
    "argv_builder",
    [
        lambda p: [str(p), "--json"],
        lambda p: ["--json", str(p)],
    ],
    ids=["path-then-json", "json-then-path"],
)
def test_main_with_combined_flags_returns_zero(sample_file, argv_builder):
    exit_code = main(argv_builder(sample_file))
    assert exit_code == 0


@pytest.mark.parametrize(
    "argv_builder",
    [
        lambda p: [str(p), "--json"],
        lambda p: ["--json", str(p)],
    ],
    ids=["path-then-json", "json-then-path"],
)
def test_main_with_combined_flags_prints_valid_json(sample_file, capsys, argv_builder):
    main(argv_builder(sample_file))
    out = capsys.readouterr().out
    data = json.loads(out)
    assert isinstance(data, (dict, list))
