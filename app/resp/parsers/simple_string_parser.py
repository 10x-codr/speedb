"""
Parser for RESP simple strings.
"""

from ..models import SimpleString
from ..utils import find_crlf
from .base_parser import BaseParser
from .exceptions import InvalidEOF


class SimpleStringParser(BaseParser):
    def parse(self, data: bytes) -> (SimpleString, int):
        end = find_crlf(data)
        if end == 0 or len(data) < end + 2:
            raise InvalidEOF()
        bytes_consumed = end + 2  # offset by 1
        return SimpleString(data[0:end].decode("utf-8")), bytes_consumed
