# """
# Tests for main parser.
# """

# import pytest
# from ..parser import parse
# from ..models import SimpleString, SimpleError, Integer, BulkString, Arrays


# def test_parse_simple_string():
#     """Test parsing simple string through main parser"""
#     raw = b"+hello\r\n"
#     result = parse(raw)
#     assert isinstance(result, SimpleString)
#     assert result.value == "hello"


# def test_parse_simple_error():
#     """Test parsing simple error through main parser"""
#     raw = b"-ERR\r\n"
#     result = parse(raw)
#     assert isinstance(result, SimpleError)
#     assert result.value == "ERR"


# def test_parse_integer():
#     """Test parsing integer through main parser"""
#     raw = b":42\r\n"
#     result = parse(raw)
#     assert isinstance(result, Integer)
#     assert result.value == 42


# def test_parse_bulk_string():
#     """Test parsing bulk string through main parser"""
#     raw = b"$5\r\nhello\r\n"
#     result = parse(raw)
#     assert isinstance(result, BulkString)
#     assert result.length == 5
#     assert result.data == "hello"


# def test_parse_array():
#     """Test parsing array through main parser"""
#     raw = b"*2\r\n+hello\r\n:42\r\n"
#     result = parse(raw)
#     assert isinstance(result, Arrays)
#     assert result.count == 2
#     assert len(result.items) == 2
#     assert isinstance(result.items[0], SimpleString)
#     assert result.items[0].value == "hello"
#     assert isinstance(result.items[1], Integer)
#     assert result.items[1].value == 42


# def test_parse_empty_data():
#     """Test parsing empty data"""
#     raw = b""
#     with pytest.raises(ValueError):
#         parse(raw)


# def test_parse_echo_command():
#     """Test parsing Redis ECHO command through main parser"""
#     # Create the ECHO command: *2\r\n$4\r\nECHO\r\n$3\r\nhey\r\n
#     raw = b"*2\r\n$4\r\nECHO\r\n$3\r\nhey\r\n"
#     result = parse(raw)
#     assert isinstance(result, Arrays)
#     assert result.count == 2
#     assert len(result.items) == 2
#     # First element: "ECHO" bulk string
#     assert isinstance(result.items[0], BulkString)
#     assert result.items[0].data == "ECHO"
#     assert result.items[0].length == 4

#     # Second element: "hey" bulk string
#     assert isinstance(result.items[1], BulkString)
#     assert result.items[1].data == "hey"
#     assert result.items[1].length == 3
