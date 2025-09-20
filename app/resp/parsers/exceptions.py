"""
Custom exceptions for RESP protocol parsing.
"""


class InvalidEOF(Exception):
    """Raised when end of file is reached unexpectedly."""

    pass


class InvalidFormat(Exception):
    """Raised when data format is invalid according to RESP protocol."""

    pass
