from enum import Enum


class CommandType(Enum):
    ECHO = "ECHO"
    PING = "PING"
    UNKNOWN = "unknown"
