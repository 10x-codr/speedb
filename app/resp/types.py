"""
Type definitions for RESP protocol parsing.
"""

from enum import Enum, auto


class DataType(Enum):
    """RESP data type identifiers."""

    STRING = auto()
    ERROR = auto()
    INTEGER = auto()
    ARRAYS = auto()
    BULK_STRING = auto()
