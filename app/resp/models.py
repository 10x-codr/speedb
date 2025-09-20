"""
RESP data model classes.
"""


class Arrays:
    """Represents a RESP array."""

    def __init__(self, count: int, items: list):
        self.count = count
        self.items = items


class BulkString:
    """Represents a RESP bulk string."""

    def __init__(self, length: int, data: str):
        self.length = length
        self.data = data


class Integer:
    """Represents a RESP integer."""

    def __init__(self, value: int):
        self.value = value


class SimpleString:
    """Represents a RESP simple string."""

    def __init__(self, value: str):
        self.value = value


class SimpleError:
    """Represents a RESP simple error."""

    def __init__(self, value: str):
        self.value = value
