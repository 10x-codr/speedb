"""
Parser for RESP integers.
"""

from ..models import Integer
from ..utils import find_crlf
from .base_parser import BaseParser
from .exceptions import InvalidEOF, InvalidFormat


class IntegerParser(BaseParser):
    def parse(self, data: bytes) -> (Integer, int):
        end = find_crlf(data)

        if len(data) < 2:
            raise InvalidEOF()

        # Extract the integer part (everything before CRLF)
        integer_part = data[0:end]

        # Check if the integer part is empty or only contains a sign
        if not integer_part or (
            len(integer_part) == 1 and integer_part[0] in (ord("-"), ord("+"))
        ):
            raise InvalidFormat("Integer value has not been specified")

        # Check for whitespace in the integer part
        bytes_consumed = end + 2  # offset by 1
        integer_str = integer_part.decode("utf-8")
        if integer_str != integer_str.strip():
            raise ValueError("Integer contains whitespace")

        try:
            return Integer(int(integer_str)), bytes_consumed
        except ValueError as e:
            raise ValueError(f"Invalid integer format: {e}")


def parse_integer(data: bytes) -> Integer:
    """
    Parse a RESP integer.

    Format: :<integer>\r\n

    Args:
        data: The bytes data to parse (without the : prefix)

    Returns:
        Integer object containing the parsed value

    Raises:
        InvalidEOF: If data is incomplete or malformed
        InvalidFormat: If integer format is invalid
        ValueError: If integer contains invalid characters or whitespace
    """
