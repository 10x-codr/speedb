"""
RESP data model classes.
"""

from abc import ABCMeta, abstractmethod


class RespObject(metaclass=ABCMeta):
    """Represents a RESP object."""

    @abstractmethod
    def serialize(self) -> bytes:
        pass


class Arrays:
    """Represents a RESP array."""

    def __init__(self, count: int, items: list):
        self.count = count
        self.items = items

    def serialize(self) -> bytes:
        return f"*{self.count}\r\n".encode("utf-8") + b"".join(
            [item.serialize() for item in self.items]
        )


class BulkString:
    """Represents a RESP bulk string."""

    def __init__(self, length: int, data: str):
        self.length = length
        self.data = data

    def serialize(self) -> bytes:
        return f"${self.length}\r\n{self.data}\r\n".encode("utf-8")


class NullBulkString:
    """Represents a RESP null bulk string."""

    def __init__(self):
        self.length = 0
        self.data = ""

    def serialize(self) -> bytes:
        return "$-1\r\n".encode("utf-8")


class Integer:
    """Represents a RESP integer."""

    def __init__(self, value: int):
        self.value = value

    def serialize(self) -> bytes:
        return f":{self.value}\r\n".encode("utf-8")


class SimpleString:
    """Represents a RESP simple string."""

    def __init__(self, value: str):
        self.value = value

    def serialize(self) -> bytes:
        return f"+{self.value}\r\n".encode("utf-8")


class SimpleError:
    """Represents a RESP simple error."""

    def __init__(self, value: str):
        self.value = value

    def serialize(self) -> bytes:
        return f"-{self.value}\r\n".encode("utf-8")


class NullArray:
    """Represents a RESP null array."""

    def __init__(self):
        self.count = 0
        self.items = []

    def serialize(self) -> bytes:
        return "*-1\r\n".encode("utf-8")
