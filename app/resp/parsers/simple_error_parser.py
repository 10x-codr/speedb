"""
Parser for RESP simple errors.
"""

from ..models import SimpleError
from ..utils import find_crlf
from .base_parser import BaseParser
from .exceptions import InvalidEOF


class SimpleErrorParser(BaseParser):
    def parse(self, data: bytes) -> (SimpleError, int):
        end = find_crlf(data)
        if end == 0 or len(data) < end + 2:
            raise InvalidEOF()
        data = data[0:end].decode("utf-8")
        bytes_consumed = end + 2  # offset by 1
        return SimpleError(data), bytes_consumed
