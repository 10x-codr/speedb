from enum import Enum


class AllowedTypes(Enum):
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    LIST = "list"
    SET = "set"
    MAP = "map"
    NULL = "null"
