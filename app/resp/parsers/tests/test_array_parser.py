"""
Tests for array parser.
"""

import pytest

from ...models import Arrays, BulkString, Integer, SimpleError, SimpleString
from ..array_parser import ArrayParser
from ..exceptions import InvalidEOF, InvalidFormat


def parse_arrays(data: bytes) -> Arrays:
    """Helper function to parse arrays using ArrayParser class"""
    parser = ArrayParser()
    result, _ = parser.parse(data)
    return result


def test_parse_arrays_empty():
    """Test parsing empty array"""
    raw = b"0\r\n"
    result = parse_arrays(raw)
    assert isinstance(result, Arrays)
    assert result.count == 0
    assert result.items == []


def test_parse_arrays_null():
    """Test parsing null array (-1)"""
    raw = b"-1\r\n"
    result = parse_arrays(raw)
    assert isinstance(result, Arrays)
    assert result.count == -1
    assert result.items == []


def test_parse_arrays_simple_strings():
    """Test parsing array of simple strings"""
    raw = b"2\r\n+hello\r\n+world\r\n"
    result = parse_arrays(raw)
    assert isinstance(result, Arrays)
    assert result.count == 2
    assert len(result.items) == 2
    assert isinstance(result.items[0], SimpleString)
    assert result.items[0].value == "hello"
    assert isinstance(result.items[1], SimpleString)
    assert result.items[1].value == "world"


def test_parse_arrays_mixed_types():
    """Test parsing array with mixed RESP types"""
    raw = b"3\r\n+hello\r\n:42\r\n$5\r\nworld\r\n"
    result = parse_arrays(raw)
    assert isinstance(result, Arrays)
    assert result.count == 3
    assert len(result.items) == 3

    # First element: SimpleString
    assert isinstance(result.items[0], SimpleString)
    assert result.items[0].value == "hello"

    # Second element: Integer
    assert isinstance(result.items[1], Integer)
    assert result.items[1].value == 42

    # Third element: BulkString
    assert isinstance(result.items[2], BulkString)
    assert result.items[2].data == "world"
    assert result.items[2].length == 5


def test_parse_arrays_nested():
    """Test parsing nested arrays"""
    raw = b"2\r\n*2\r\n+hello\r\n+world\r\n:42\r\n"
    result = parse_arrays(raw)
    assert isinstance(result, Arrays)
    assert result.count == 2
    assert len(result.items) == 2

    # First element: nested array
    assert isinstance(result.items[0], Arrays)
    assert result.items[0].count == 2
    assert len(result.items[0].items) == 2
    assert isinstance(result.items[0].items[0], SimpleString)
    assert result.items[0].items[0].value == "hello"
    assert isinstance(result.items[0].items[1], SimpleString)
    assert result.items[0].items[1].value == "world"

    # Second element: Integer
    assert isinstance(result.items[1], Integer)
    assert result.items[1].value == 42


def test_parse_arrays_with_errors():
    """Test parsing array with error elements"""
    raw = b"2\r\n-ERR\r\n+OK\r\n"
    result = parse_arrays(raw)
    assert isinstance(result, Arrays)
    assert result.count == 2
    assert len(result.items) == 2

    # First element: Error
    assert isinstance(result.items[0], SimpleError)
    assert result.items[0].value == "ERR"

    # Second element: SimpleString
    assert isinstance(result.items[1], SimpleString)
    assert result.items[1].value == "OK"


def test_parse_arrays_invalid_count():
    """Test parsing array with invalid count"""
    raw = b"abc\r\n+hello\r\n"
    with pytest.raises(InvalidFormat):
        parse_arrays(raw)


def test_parse_arrays_negative_count():
    """Test parsing array with negative count (other than -1)"""
    raw = b"-2\r\n+hello\r\n"
    with pytest.raises(InvalidFormat):
        parse_arrays(raw)


def test_parse_arrays_incomplete_data():
    """Test parsing array with incomplete data"""
    raw = b"2\r\n+hello\r\n"
    with pytest.raises(InvalidEOF):
        parse_arrays(raw)


def test_parse_arrays_no_crlf():
    """Test parsing array with no CRLF"""
    raw = b"1\r\n+hello"
    with pytest.raises(InvalidEOF):
        parse_arrays(raw)


def test_parse_arrays_single_element():
    """Test parsing array with single element"""
    raw = b"1\r\n:123\r\n"
    result = parse_arrays(raw)
    assert isinstance(result, Arrays)
    assert result.count == 1
    assert len(result.items) == 1
    assert isinstance(result.items[0], Integer)
    assert result.items[0].value == 123


def test_parse_arrays_large_count():
    """Test parsing array with large count"""
    raw = b"3\r\n:1\r\n:2\r\n:3\r\n"
    result = parse_arrays(raw)
    assert isinstance(result, Arrays)
    assert result.count == 3
    assert len(result.items) == 3
    for i, item in enumerate(result.items, 1):
        assert isinstance(item, Integer)
        assert item.value == i


def test_parse_arrays_with_bulk_strings():
    """Test parsing array with bulk strings"""
    raw = b"2\r\n$5\r\nhello\r\n$0\r\n\r\n"
    result = parse_arrays(raw)
    assert isinstance(result, Arrays)
    assert result.count == 2
    assert len(result.items) == 2

    # First element: BulkString with content
    assert isinstance(result.items[0], BulkString)
    assert result.items[0].data == "hello"
    assert result.items[0].length == 5

    # Second element: Empty BulkString
    assert isinstance(result.items[1], BulkString)
    assert result.items[1].data == ""
    assert result.items[1].length == 0


def test_parse_arrays_echo_command():
    """Test parsing Redis ECHO command array"""
    # Create the ECHO command:
    # Remove the * prefix for parse_arrays function
    raw = b"2\r\n$4\r\nECHO\r\n$3\r\nhey\r\n"
    result = parse_arrays(raw)
    assert isinstance(result, Arrays)
    assert result.count == 2
    assert len(result.items) == 2

    # First element: "ECHO" bulk string
    assert isinstance(result.items[0], BulkString)
    assert result.items[0].data == "ECHO"
    assert result.items[0].length == 4

    # Second element: "hey" bulk string
    assert isinstance(result.items[1], BulkString)
    assert result.items[1].data == "hey"
    assert result.items[1].length == 3


def test_parse_arrays_complex_nested():
    """Test parsing complex nested arrays"""
    # Array containing: [["a", "b"], 123, ["c", ["d", "e"]]]
    raw = b"3\r\n*2\r\n+a\r\n+b\r\n:123\r\n*2\r\n+c\r\n*2\r\n+d\r\n+e\r\n"
    result = parse_arrays(raw)
    assert isinstance(result, Arrays)
    assert result.count == 3
    assert len(result.items) == 3

    # First element: ["a", "b"]
    assert isinstance(result.items[0], Arrays)
    assert result.items[0].count == 2
    assert isinstance(result.items[0].items[0], SimpleString)
    assert result.items[0].items[0].value == "a"
    assert isinstance(result.items[0].items[1], SimpleString)
    assert result.items[0].items[1].value == "b"

    # Second element: 123
    assert isinstance(result.items[1], Integer)
    assert result.items[1].value == 123

    # Third element: ["c", ["d", "e"]]
    assert isinstance(result.items[2], Arrays)
    assert result.items[2].count == 2
    assert isinstance(result.items[2].items[0], SimpleString)
    assert result.items[2].items[0].value == "c"

    # Nested array ["d", "e"]
    assert isinstance(result.items[2].items[1], Arrays)
    assert result.items[2].items[1].count == 2
    assert isinstance(result.items[2].items[1].items[0], SimpleString)
    assert result.items[2].items[1].items[0].value == "d"
    assert isinstance(result.items[2].items[1].items[1], SimpleString)
    assert result.items[2].items[1].items[1].value == "e"


def test_parse_arrays_with_negative_integers():
    """Test parsing array with negative integers"""
    raw = b"2\r\n:-123\r\n:456\r\n"
    result = parse_arrays(raw)
    assert isinstance(result, Arrays)
    assert result.count == 2
    assert len(result.items) == 2
    assert isinstance(result.items[0], Integer)
    assert result.items[0].value == -123
    assert isinstance(result.items[1], Integer)
    assert result.items[1].value == 456


def test_parse_arrays_empty_bulk_strings():
    """Test parsing array with empty bulk strings"""
    raw = b"2\r\n$0\r\n\r\n$3\r\nabc\r\n"
    result = parse_arrays(raw)
    assert isinstance(result, Arrays)
    assert result.count == 2
    assert len(result.items) == 2

    # First element: empty bulk string
    assert isinstance(result.items[0], BulkString)
    assert result.items[0].data == ""
    assert result.items[0].length == 0

    # Second element: bulk string with content
    assert isinstance(result.items[1], BulkString)
    assert result.items[1].data == "abc"
    assert result.items[1].length == 3
