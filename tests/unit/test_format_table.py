# AC#2: format_table formats rows as word\tcount lines separated by \n and returns '' for empty input.
# Verify format_table joins word\tcount lines with \n without trailing newline and returns '' for empty input.

from wordfreq.cli import format_table


def test_format_table_two_rows_joins_tab_separated_lines_with_newline():
    rows = [("the", 3), ("cat", 1)]

    result = format_table(rows)

    assert result == "the\t3\ncat\t1"


def test_format_table_multiple_rows_has_no_trailing_newline():
    rows = [("the", 3), ("cat", 1), ("sat", 2)]

    result = format_table(rows)

    assert not result.endswith("\n")


def test_format_table_single_row_formats_word_tab_count():
    rows = [("hello", 7)]

    result = format_table(rows)

    assert result == "hello\t7"


def test_format_table_empty_input_returns_empty_string():
    result = format_table([])

    assert result == ""
