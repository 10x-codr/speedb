from typing import Any

from app.commands.base import BaseCommand
from app.commands.types import CommandType
from app.datastore.data_store import Datastore
from app.datastore.entry_value import ListValue
from app.resp.models import BulkString, NullBulkString


class LPopCommand(BaseCommand):
    def __init__(self, datastore: Datastore):
        self.datastore = datastore

    @property
    def name(self) -> CommandType:
        return CommandType.LPOP

    def on_execute(self, args: list) -> Any:
        if len(args) != 1:
            raise ValueError(f"{self.name} command requires exactly one argument")
        for arg in args:
            if not isinstance(arg, BulkString):
                raise ValueError(f"{self.name} command requires bulk string arguments")
        key = args[0].data

        if not self.datastore.contains(key):
            return NullBulkString()
        array: ListValue = self.datastore.get(key)
        if array.length() == 0:
            return NullBulkString()
        popped_value = array.popleft()
        return BulkString(length=len(popped_value), data=popped_value)
