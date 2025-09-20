"""
Utility functions for RESP protocol parsing.
"""

import re

from .parsers.exceptions import InvalidEOF
from .types import DataType


def find_crlf(data: bytes) -> int:
    """
    Find the position of CRLF (\r\n) in the data.

    Args:
        data: The bytes data to search in

    Returns:
        The position of the CRLF sequence

    Raises:
        InvalidEOF: If CRLF is not found or data is too short
    """
    if len(data) < 2:
        raise InvalidEOF()

    i = 0
    while i < len(data) - 1:
        if data[i] == ord("\r") and data[i + 1] == ord("\n"):
            return i
        i += 1

    raise InvalidEOF()


def is_positive_integer(s: str) -> bool:
    """
    Check if string represents a positive integer (1-9 followed by digits).

    Args:
        s: String to validate

    Returns:
        True if string is a positive integer, False otherwise
    """
    pattern = r"^[1-9][0-9]*$"
    return bool(re.fullmatch(pattern, s))


def is_non_negative_integer(s: str) -> bool:
    """
    Check if string represents a non-negative integer (0 or positive).

    Args:
        s: String to validate

    Returns:
        True if string is a non-negative integer, False otherwise
    """
    pattern = r"^(0|[1-9][0-9]*)$"
    return bool(re.fullmatch(pattern, s))


def identify_data_type(char: bytes) -> "DataType":
    """
    Identify the RESP data type from the first character.

    Args:
        char: The first byte of the data

    Returns:
        The corresponding DataType enum value

    Raises:
        ValueError: If the character is not a valid RESP type identifier
    """

    if char == ord("+"):
        return DataType.STRING
    if char == ord("-"):
        return DataType.ERROR
    elif char == ord(":"):
        return DataType.INTEGER
    elif char == ord("*"):
        return DataType.ARRAYS
    elif char == ord("$"):
        return DataType.BULK_STRING

    raise ValueError(f"Invalid character: {chr(char)} provided.")
