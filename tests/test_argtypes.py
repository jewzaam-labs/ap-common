"""Tests for ap_common.argtypes."""

import argparse

import pytest

from ap_common.argtypes import nonnegative_float, positive_int


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tool")
    parser.add_argument("--count", type=positive_int)
    parser.add_argument("--cutoff", type=nonnegative_float)
    return parser


class TestPositiveInt:
    @pytest.mark.parametrize(
        "text,expected", [("1", 1), ("42", 42), (" 7 ", 7), ("+3", 3)]
    )
    def test_valid(self, text, expected):
        assert positive_int(text) == expected

    @pytest.mark.parametrize("text", ["0", "-1", " -5 "])
    def test_below_one(self, text):
        with pytest.raises(argparse.ArgumentTypeError, match="must be >= 1"):
            positive_int(text)

    @pytest.mark.parametrize("text", ["abc", "", "1.5", "nan", "inf", "1e3"])
    def test_not_an_integer(self, text):
        with pytest.raises(argparse.ArgumentTypeError, match="not an integer"):
            positive_int(text)

    def test_message_names_text(self):
        with pytest.raises(argparse.ArgumentTypeError, match="'0'"):
            positive_int("0")


class TestNonnegativeFloat:
    @pytest.mark.parametrize(
        "text,expected",
        [("0", 0.0), ("0.0", 0.0), ("2.5", 2.5), (" 3 ", 3.0), ("1e3", 1000.0)],
    )
    def test_valid(self, text, expected):
        assert nonnegative_float(text) == expected

    @pytest.mark.parametrize("text", ["-0.1", "-1", " -2 ", "-inf"])
    def test_negative(self, text):
        with pytest.raises(argparse.ArgumentTypeError, match=">= 0"):
            nonnegative_float(text)

    @pytest.mark.parametrize("text", ["nan", "NaN", "inf", "Infinity", "+inf"])
    def test_not_finite(self, text):
        with pytest.raises(argparse.ArgumentTypeError, match="finite"):
            nonnegative_float(text)

    @pytest.mark.parametrize("text", ["abc", "", "1,5"])
    def test_not_a_number(self, text):
        with pytest.raises(argparse.ArgumentTypeError, match="not a number"):
            nonnegative_float(text)

    def test_message_names_text(self):
        with pytest.raises(argparse.ArgumentTypeError, match="'-3'"):
            nonnegative_float("-3")


class TestThroughArgparse:
    def test_valid_values_parsed(self):
        args = _parser().parse_args(["--count", "4", "--cutoff", "0"])
        assert args.count == 4
        assert args.cutoff == 0.0

    @pytest.mark.parametrize(
        "argv,option",
        [
            (["--count", "0"], "--count"),
            (["--count", "x"], "--count"),
            (["--cutoff", "-1"], "--cutoff"),
            (["--cutoff", "nan"], "--cutoff"),
        ],
    )
    def test_invalid_exits_2_naming_option(self, argv, option, capsys):
        with pytest.raises(SystemExit) as exc:
            _parser().parse_args(argv)
        assert exc.value.code == 2
        err = capsys.readouterr().err
        assert option in err
        assert argv[1] in err
