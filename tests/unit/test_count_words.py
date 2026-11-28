# Criterion (AC#1): count_words extracts [A-Za-z0-9]+ tokens, lowercases by default,
# filters by min_len, sorts by (-count, word).
# Subtask: count-words-tokenize-sort-py. Target: wordfreq/cli.py::count_words.

import pytest

from wordfreq.cli import count_words


def test_count_words_extracts_alnum_tokens_only():
    text = "hello, world! foo_bar 42 x-y"
    words = {word for word, _ in count_words(text)}
    assert words == {"hello", "world", "foo", "bar", "42", "x", "y"}


def test_count_words_lowercases_by_default():
    result = count_words("Apple apple APPLE")
    assert result == [("apple", 3)]


def test_count_words_preserves_case_when_ignore_case_false():
    result = dict(count_words("Apple apple", ignore_case=False))
    assert result == {"Apple": 1, "apple": 1}


def test_count_words_filters_by_min_len():
    result = {word for word, _ in count_words("a bb ccc dddd", min_len=3)}
    assert result == {"ccc", "dddd"}


@pytest.mark.parametrize(
    "text,expected",
    [
        ("b a b c a b", [("b", 3), ("a", 2), ("c", 1)]),
        ("zeta alpha", [("alpha", 1), ("zeta", 1)]),
    ],
    ids=["count_desc_then_word", "ties_broken_alphabetically"],
)
def test_count_words_sorts_by_count_desc_then_word_asc(text, expected):
    assert count_words(text) == expected
