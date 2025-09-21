from enum import Enum


class CommandType(Enum):
    # Simple commands
    ECHO = "ECHO"
    PING = "PING"
    # Primitive commands
    SET = "SET"
    GET = "GET"
    # List commands
    RPUSH = "RPUSH"
    LRANGE = "LRANGE"
    LPUSH = "LPUSH"
    # Unknown commands
    UNKNOWN = "unknown"
