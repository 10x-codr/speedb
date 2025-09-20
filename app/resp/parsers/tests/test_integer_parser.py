"""
Tests for integer parser.
"""

import pytest

from ...models import Integer
from ..exceptions import InvalidEOF, InvalidFormat
from ..integer_parser import IntegerParser

parser = IntegerParser()


def test_parse_integer_positive():
    """Test parsing positive integers"""
    raw = b"123\r\n"
    result, bytes_consumed = parser.parse(raw)
    assert isinstance(result, Integer)
    assert result.value == 123
    assert bytes_consumed == 5


def test_parse_integer_negative():
    """Test parsing negative integers"""
    raw = b"-456\r\n"
    result, bytes_consumed = parser.parse(raw)
    assert isinstance(result, Integer)
    assert result.value == -456
    assert bytes_consumed == 6


def test_parse_integer_zero():
    """Test parsing zero"""
    raw = b"0\r\n"
    result, bytes_consumed = parser.parse(raw)
    assert isinstance(result, Integer)
    assert result.value == 0
    assert bytes_consumed == 3


def test_parse_integer_large_positive():
    """Test parsing large positive integers"""
    raw = b"2147483647\r\n"  # Max 32-bit signed int
    result, bytes_consumed = parser.parse(raw)
    assert isinstance(result, Integer)
    assert result.value == 2147483647
    assert bytes_consumed == 12


def test_parse_integer_large_negative():
    """Test parsing large negative integers"""
    raw = b"-2147483648\r\n"  # Min 32-bit signed int
    result, bytes_consumed = parser.parse(raw)
    assert isinstance(result, Integer)
    assert result.value == -2147483648
    assert bytes_consumed == 13


def test_parse_integer_with_extra_data():
    """Test parsing integer when there's extra data after CRLF"""
    raw = b"42\r\nmore data here"
    result, bytes_consumed = parser.parse(raw)
    assert isinstance(result, Integer)
    assert result.value == 42
    assert bytes_consumed == 4


def test_parse_integer_empty():
    """Test parsing empty integer (should raise InvalidFormat)"""
    raw = b"\r\n"
    with pytest.raises(InvalidFormat):
        parser.parse(raw)


def test_parse_integer_only_plus():
    """Test parsing only plus sign (should raise InvalidFormat)"""
    raw = b"+\r\n"
    with pytest.raises(InvalidFormat):
        parser.parse(raw)


def test_parse_integer_only_minus():
    """Test parsing only minus sign (should raise InvalidFormat)"""
    raw = b"-\r\n"
    with pytest.raises(InvalidFormat):
        parser.parse(raw)


def test_parse_integer_incomplete_crlf():
    """Test parsing integer with incomplete CRLF (should raise InvalidEOF)"""
    raw = b"123\r"
    with pytest.raises(InvalidEOF):
        parser.parse(raw)


def test_parse_integer_no_crlf():
    """Test parsing integer with no CRLF (should raise InvalidEOF)"""
    raw = b"123"
    with pytest.raises(InvalidEOF):
        parser.parse(raw)


def test_parse_integer_too_short():
    """Test parsing integer with insufficient data (should raise InvalidEOF)"""
    raw = b"1"
    with pytest.raises(InvalidEOF):
        parser.parse(raw)


def test_parse_integer_invalid_characters():
    """Test parsing integer with invalid characters (should raise ValueError)"""
    raw = b"12a\r\n"
    with pytest.raises(ValueError):
        parser.parse(raw)


def test_parse_integer_float():
    """Test parsing float as integer (should raise ValueError)"""
    raw = b"12.5\r\n"
    with pytest.raises(ValueError):
        parser.parse(raw)


def test_parse_integer_leading_zeros():
    """Test parsing integer with leading zeros"""
    raw = b"007\r\n"
    result, bytes_consumed = parser.parse(raw)
    assert isinstance(result, Integer)
    assert result.value == 7
    assert bytes_consumed == 5


def test_parse_integer_whitespace():
    """Test parsing integer with whitespace (should raise ValueError)"""
    raw = b" 123 \r\n"
    with pytest.raises(ValueError):
        parser.parse(raw)


def test_parse_integer_plus_prefix():
    """Test parsing integer with explicit plus prefix"""
    raw = b"+789\r\n"
    result, bytes_consumed = parser.parse(raw)
    assert isinstance(result, Integer)
    assert result.value == 789
    assert bytes_consumed == 6


def test_parse_integer_multiple_signs():
    """Test parsing integer with multiple signs (should raise ValueError)"""
    raw = b"++123\r\n"
    with pytest.raises(ValueError):
        parser.parse(raw)


def test_parse_integer_very_long():
    """Test parsing very long integer"""
    raw = b"123456789012345678901234567890\r\n"
    result, bytes_consumed = parser.parse(raw)
    assert isinstance(result, Integer)
    assert result.value == 123456789012345678901234567890
    assert bytes_consumed == 32
