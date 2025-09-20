from enum import Enum


class CommandType(Enum):
    ECHO = "ECHO"
    PING = "PING"
    SET = "SET"
    GET = "GET"
    RPUSH = "RPUSH"
    UNKNOWN = "unknown"
