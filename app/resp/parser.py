"""
Main RESP parser that orchestrates all individual parsers.
"""

from typing import Any

from ..config.logging_config import setup_logging
from .parsers.array_parser import ArrayParser
from .parsers.base_parser import BaseParser
from .parsers.bulk_string_parser import BulkStringParser
from .parsers.integer_parser import IntegerParser
from .parsers.simple_error_parser import SimpleErrorParser
from .parsers.simple_string_parser import SimpleStringParser
from .types import DataType
from .utils import identify_data_type

logger = setup_logging()


class RespParser:
    def __init__(self):
        self.simple_string_parser = SimpleStringParser()
        self.simple_error_parser = SimpleErrorParser()
        self.integer_parser = IntegerParser()
        self.bulk_string_parser = BulkStringParser()
        self.array_parser = ArrayParser()

    def parse(self, data: bytes) -> (Any, int):
        """
        Parse RESP data and return the appropriate object.

        Args:
            data: The bytes data to parse

        Returns:
            Parsed RESP object (SimpleString, SimpleError, Integer, BulkString, or Arrays)

        Raises:
            ValueError: If data type is unknown
        """

        if not data:
            raise ValueError("Empty data provided")
        data_type = identify_data_type(data[0])
        logger.debug(f"Data type: {data_type}")
        parser = self.resolve_parser(data_type)
        command, value = parser.parse(data[1:])
        logger.debug(f"Parsed data: {command}, {value}")
        return command, value

    def resolve_parser(self, data_type: DataType) -> BaseParser:
        if data_type == DataType.STRING:
            return self.simple_string_parser
        elif data_type == DataType.ERROR:
            return self.simple_error_parser
        elif data_type == DataType.INTEGER:
            return self.integer_parser
        elif data_type == DataType.BULK_STRING:
            return self.bulk_string_parser
        elif data_type == DataType.ARRAYS:
            return self.array_parser
