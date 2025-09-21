from typing import Any

from app.datastore.data_store import Datastore
from app.datastore.entry_value import EntryValue
from app.resp.models import BulkString, Integer

from .base import BaseCommand
from .types import CommandType


class RPushCommand(BaseCommand):
    def __init__(self, datastore: Datastore):
        self.datastore = datastore

    @property
    def name(self) -> CommandType:
        return CommandType.RPUSH

    def on_execute(self, args: list) -> Any:
        if len(args) < 2:
            raise ValueError(f"{self.name} command requires aleast two arguments")
        for arg in args:
            if not isinstance(arg, BulkString):
                raise ValueError(f"{self.name} command requires bulk string arguments")
        args = [arg.data for arg in args]
        key = args[0]

        count = 0
        if not self.datastore.contains(key):
            entry_value = EntryValue(args[1:])
            self.datastore.set(key, entry_value)
            count = len(args[1:])
        else:
            value_obj: EntryValue = self.datastore.get(key)
            existing_values = value_obj.get_value()
            existing_values.extend(args[1:])
            self.datastore.set(key, value_obj)
            count = len(existing_values)
        return Integer(value=count)
