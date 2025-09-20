from typing import Any

from app.datastore.data_store import Datastore
from app.datastore.entry_value import EntryValue
from app.resp.models import Integer

from .base import BaseCommand
from .types import CommandType


class RPushCommand(BaseCommand):
    def __init__(self, datastore: Datastore):
        self.datastore = datastore

    @property
    def name(self) -> CommandType:
        return CommandType.RPUSH

    def execute(self, args: list) -> Any:
        if len(args) < 2:
            raise ValueError(f"{self.name} command requires aleast two arguments")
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
            value_obj.set_value(existing_values)
            self.datastore.set(key, value_obj)
            count = len(existing_values)
        return Integer(value=count)
