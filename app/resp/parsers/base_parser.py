from abc import ABCMeta, abstractmethod
from typing import Any


class BaseParser(metaclass=ABCMeta):
    @abstractmethod
    def parse(self, data: bytes) -> (Any, int):
        pass
