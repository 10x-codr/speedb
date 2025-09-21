import re
from abc import ABCMeta, abstractmethod
from collections import deque
from datetime import datetime, timezone
from enum import Enum

from app.utils import now_ms


class ValueType(Enum):
    PRIMITIVE = "primitive"
    LIST = "collection_list"
    STREAM = "stream"


class BaseValue(metaclass=ABCMeta):
    def __init__(
        self,
        value: any,
        value_type: ValueType,
        expires_at: int = None,
    ):
        self._value = value
        self._type = value_type
        self._expires_at = expires_at

    def get_value(self) -> any:
        return self._value

    def get_type(self) -> ValueType:
        return self._type

    def get_expires_at(self) -> int:
        return self._expires_at

    def is_expired(self) -> bool:
        return self._expires_at is not None and self._expires_at < now_ms()


class PrimitiveValue(BaseValue):
    def __init__(self, value: any, expires_at: int = None):
        super().__init__(value, ValueType.PRIMITIVE, expires_at)


class ListValue(BaseValue):
    def __init__(self, value: deque):
        super().__init__(value, ValueType.LIST)

    def length(self) -> int:
        return len(self._value)

    def add(self, value: any):
        self._value.append(value)

    def extend(self, values: list):
        self._value.extend(values)

    def extendleft(self, values: list):
        self._value.extendleft(values)

    def appendleft(self, value: any):
        self._value.appendleft(value)

    def popleft(self):
        return self._value.popleft()
