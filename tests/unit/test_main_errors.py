# Criterion (AC#3): return 2 with non-empty stderr on invalid arguments or
# missing files; --top 0 succeeds (returns 0 with no rows).
import pytest

from wordfreq.cli import main


@pytest.fixture
def sample_file(tmp_path):
    path = tmp_path / "input.txt"
    path.write_text("the quick brown fox jumps over the lazy dog the fox\n", encoding="utf-8")
    return path


@pytest.mark.parametrize(
    "argv_builder",
    [
        lambda f: ["--top", "-1", str(f)],
        lambda f: ["--top", "-5", str(f)],
        lambda f: ["--min-len", "0", str(f)],
    ],
    ids=["negative_top_minus_one", "negative_top_minus_five", "min_len_zero"],
)
def test_main_invalid_argument_returns_two(argv_builder, sample_file, capsys):
    rc = main(argv_builder(sample_file))
    assert rc == 2


@pytest.mark.parametrize(
    "argv_builder",
    [
        lambda f: ["--top", "-1", str(f)],
        lambda f: ["--top", "-5", str(f)],
        lambda f: ["--min-len", "0", str(f)],
    ],
    ids=["negative_top_minus_one", "negative_top_minus_five", "min_len_zero"],
)
def test_main_invalid_argument_writes_stderr(argv_builder, sample_file, capsys):
    main(argv_builder(sample_file))
    captured = capsys.readouterr()
    assert captured.err.strip() != ""


def test_main_missing_file_returns_two(tmp_path, capsys):
    missing = tmp_path / "does_not_exist.txt"
    rc = main([str(missing)])
    assert rc == 2


def test_main_missing_file_writes_stderr(tmp_path, capsys):
    missing = tmp_path / "does_not_exist.txt"
    main([str(missing)])
    captured = capsys.readouterr()
    assert captured.err.strip() != ""


def test_main_top_zero_returns_zero(sample_file, capsys):
    rc = main(["--top", "0", str(sample_file)])
    assert rc == 0


def test_main_top_zero_emits_no_rows(sample_file, capsys):
    main(["--top", "0", str(sample_file)])
    captured = capsys.readouterr()
    rows = [line for line in captured.out.splitlines() if line.strip()]
    assert rows == []
