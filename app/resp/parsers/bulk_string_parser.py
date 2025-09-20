"""
Parser for RESP bulk strings.
"""

from ..models import BulkString
from ..utils import find_crlf, is_non_negative_integer
from .base_parser import BaseParser
from .exceptions import InvalidEOF, InvalidFormat


class BulkStringParser(BaseParser):
    def parse(self, data: bytes) -> (BulkString, int):
        end = find_crlf(data)

        length = data[0:end].decode("utf-8")
        if not is_non_negative_integer(length):
            raise InvalidFormat(
                f"length parameter should be a non-negative integer, received: {length}"
            )
        length = int(length)
        start = end + 2
        end_of_content = start + length

        if (len(data[start:]) < length + 2) or (
            find_crlf(data[end_of_content:]) != 0
        ):  # not enough data - +2 to account for crlf
            raise InvalidEOF()

        content = data[start:end_of_content].decode("utf-8")
        return BulkString(length=length, data=content), end_of_content + 2


def parse_bulk_string(data: bytes) -> BulkString:
    """
    Parse a RESP bulk string.

    Format: $<length>\r\n<data>\r\n

    Args:
        data: The bytes data to parse (without the $ prefix)

    Returns:
        BulkString object containing the parsed length and data

    Raises:
        InvalidEOF: If data is incomplete or malformed
        InvalidFormat: If length format is invalid
    """
