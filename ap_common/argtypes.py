"""
Shared argparse ``type=`` callables for numeric command-line options.

Each validator takes the raw option text and returns the parsed number, or
raises ``argparse.ArgumentTypeError`` with the offending text so argparse
reports it against the option and exits with status 2.

Example usage in external tools:

    from ap_common.argtypes import nonnegative_float, positive_int

    parser.add_argument("--workers", type=positive_int, default=1)
    parser.add_argument("--max-hfr", type=nonnegative_float)
"""

import argparse
import math


def positive_int(text: str) -> int:
    """
    argparse type: an integer >= 1.

    Args:
        text: Raw option text. Surrounding whitespace is ignored.

    Returns:
        The parsed integer.

    Raises:
        argparse.ArgumentTypeError: If text is not an integer or is below 1.
    """
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not an integer: {text!r}") from None
    if value < 1:
        raise argparse.ArgumentTypeError(f"must be >= 1: {text!r}")
    return value


def nonnegative_float(text: str) -> float:
    """
    argparse type: a finite number >= 0 (NaN and infinity are rejected).

    Args:
        text: Raw option text. Surrounding whitespace is ignored.

    Returns:
        The parsed float.

    Raises:
        argparse.ArgumentTypeError: If text is not a number, is NaN or
            infinite, or is negative.
    """
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a number: {text!r}") from None
    if not math.isfinite(value) or value < 0:
        raise argparse.ArgumentTypeError(f"must be a finite number >= 0: {text!r}")
    return value
