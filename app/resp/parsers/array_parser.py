"""
Parser for RESP arrays.
"""

from ..models import Arrays
from ..utils import find_crlf, identify_data_type, is_non_negative_integer
from .base_parser import BaseParser
from .bulk_string_parser import BulkStringParser
from .exceptions import InvalidEOF, InvalidFormat
from .integer_parser import IntegerParser
from .simple_error_parser import SimpleErrorParser
from .simple_string_parser import SimpleStringParser


class ArrayParser(BaseParser):
    def parse(self, data: bytes) -> (Arrays, int):
        end = find_crlf(data)
        if end == 0 or len(data) < end + 2:
            raise InvalidEOF()

        count_str = data[0:end].decode("utf-8")

        # Handle null array (-1)
        if count_str == "-1":
            return Arrays(count=-1, items=[]), end + 2

        # Validate count is non-negative integer
        if not is_non_negative_integer(count_str):
            raise InvalidFormat(
                f"count parameter should be a non-negative integer, received: {count_str}"
            )

        count = int(count_str)
        items = []
        current_pos = end + 2  # Skip the CRLF after count

        # Parse each element in the array
        for _ in range(count):
            if current_pos >= len(data):
                raise InvalidEOF()

            # Identify the data type of the next element
            data_type = identify_data_type(data[current_pos])
            current_pos += 1  # Skip the type identifier

            # Parse based on type
            if data_type.value == 1:  # STRING
                parser = SimpleStringParser()
                item, consumed = parser.parse(data[current_pos:])
                items.append(item)
                current_pos += consumed
            elif data_type.value == 2:  # ERROR
                parser = SimpleErrorParser()
                item, consumed = parser.parse(data[current_pos:])
                items.append(item)
                current_pos += consumed
            elif data_type.value == 3:  # INTEGER
                parser = IntegerParser()
                item, consumed = parser.parse(data[current_pos:])
                items.append(item)
                current_pos += consumed
            elif data_type.value == 4:  # ARRAYS (nested)
                parser = ArrayParser()
                item, consumed = parser.parse(data[current_pos:])
                items.append(item)
                current_pos += consumed
            elif data_type.value == 5:  # BULK_STRING
                parser = BulkStringParser()
                item, consumed = parser.parse(data[current_pos:])
                items.append(item)
                current_pos += consumed

        return Arrays(count=count, items=items), current_pos
