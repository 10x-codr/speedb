from typing import Any

from app.datastore.data_store import Datastore
from app.resp.models import BulkString, NullBulkString

from .base import BaseCommand
from .types import CommandType


class GetCommand(BaseCommand):
    def __init__(self, datastore: Datastore):
        self.datastore = datastore

    @property
    def name(self) -> CommandType:
        return CommandType.GET

    def execute(self, args: list) -> Any:
        print(f"Executing {self.name} command with args: {args}")
        if len(args) != 1:
            raise ValueError(f"{self.name} command requires exactly one argument")
        key = args[0]
        if not self.datastore.contains(key):
            return NullBulkString()
        if self.datastore.get(key).is_expired():
            print(f"Key {key} is expired, deleting it")
            self.datastore.delete(key)
            return NullBulkString()
        value_obj = self.datastore.get(key)
        return BulkString(length=len(value_obj.get_value()), data=value_obj.get_value())
