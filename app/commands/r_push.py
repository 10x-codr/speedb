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
        if len(args) != 2:
            raise ValueError(f"{self.name} command requires exactly two arguments")
        key, value = args[0], args[1]

        count = 0
        if not self.datastore.contains(key):
            self.datastore.set(key, EntryValue([value]))
            count = 1
        else:
            value_obj: EntryValue = self.datastore.get(key)
            value_obj.get_value().append(value)
            self.datastore.set(key, value_obj)
            count = len(value_obj.get_value())
        return Integer(value=count)
