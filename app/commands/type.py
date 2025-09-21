from calendar import c
from enum import Enum
from typing import Any

from app.commands.base import BaseCommand
from app.commands.types import CommandType
from app.datastore.data_store import Datastore
from app.resp.models import BulkString, SimpleString


class KeyType(Enum):
    STRING = "string"
    LIST = "list"
    SET = "set"
    ZSET = "zset"
    HASH = "hash"
    NONE = "none"


class TypeCommand(BaseCommand):
    def __init__(self, datastore: Datastore):
        self.datastore = datastore

    @property
    def name(self) -> CommandType:
        return CommandType.TYPE

    async def on_execute(self, args: list) -> Any:
        if len(args) != 1:
            raise ValueError(f"{self.name} command requires exactly one argument")
        for arg in args:
            if not isinstance(arg, BulkString):
                raise ValueError(f"{self.name} command requires bulk string arguments")
        args = [arg.data for arg in args]
        key = args[0]
        if not await self.datastore.contains(key):
            return SimpleString(value=KeyType.NONE.value)
        else:
            return SimpleString(value=KeyType.STRING.value)
