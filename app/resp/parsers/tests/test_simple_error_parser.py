"""
Tests for simple error parser.
"""

import pytest

from ...models import SimpleError
from ..exceptions import InvalidEOF
from ..simple_error_parser import SimpleErrorParser

parser = SimpleErrorParser()


def test_parse_simple_error_valid():
    """Test parsing valid simple error"""
    raw = b"error\r\n"
    result, bytes_consumed = parser.parse(raw)
    assert isinstance(result, SimpleError)
    assert result.value == "error"
    assert bytes_consumed == 7


def test_parse_simple_error_invalid_crlf():
    """Test parsing simple error with invalid CRLF"""
    raw = b"error\r"
    with pytest.raises(InvalidEOF):
        parser.parse(raw)


def test_parse_simple_error_invalid_eof():
    """Test parsing simple error with invalid EOF"""
    raw = b"error"
    with pytest.raises(InvalidEOF):
        parser.parse(raw)
