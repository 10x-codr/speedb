"""
Tests for simple string parser.
"""

import pytest

from ...models import SimpleString
from ..exceptions import InvalidEOF
from ..simple_string_parser import SimpleStringParser

parser = SimpleStringParser()


def test_parse_simple_string_valid():
    """Test parsing valid simple string"""

    raw = b"hello\r\n"
    result, num_bytes = parser.parse(raw)
    assert isinstance(result, SimpleString)
    assert result.value == "hello"
    assert num_bytes == 7


def test_parse_simple_string_invalid_crlf():
    """Test parsing simple string with invalid CRLF"""
    raw = b"hello\r"
    with pytest.raises(InvalidEOF):
        parser.parse(raw)


def test_parse_simple_string_invalid_eof():
    """Test parsing simple string with invalid EOF"""
    raw = b"hello"
    with pytest.raises(InvalidEOF):
        parser.parse(raw)
