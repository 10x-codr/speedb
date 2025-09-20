"""
Tests for bulk string parser.
"""

import pytest

from ...models import BulkString
from ..bulk_string_parser import BulkStringParser
from ..exceptions import InvalidEOF, InvalidFormat

parser = BulkStringParser()


def test_parse_bulk_string_valid():
    """Test parsing valid bulk string"""
    raw = b"5\r\nhello\r\n"
    result, bytes_consumed = parser.parse(raw)
    assert isinstance(result, BulkString)
    assert result.length == 5
    assert result.data == "hello"
    assert bytes_consumed == 10


def test_parse_bulk_string_invalid_length():
    """Test parsing bulk string with invalid length"""
    raw = b"abc\r\nhello\r\n"
    with pytest.raises(InvalidFormat):
        parser.parse(raw)


def test_parse_bulk_string_incomplete_data():
    """Test parsing bulk string with incomplete data"""
    raw = b"5\r\nhel"
    with pytest.raises(InvalidEOF):
        parser.parse(raw)


def test_parse_bulk_string_empty():
    """Test parsing empty bulk string"""
    raw = b"0\r\n\r\n"
    result, bytes_consumed = parser.parse(raw)
    assert isinstance(result, BulkString)
    assert result.length == 0
    assert result.data == ""
    assert bytes_consumed == 5
