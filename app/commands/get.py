from typing import Any

from app.datastore import Datastore
from app.resp.models import BulkString, NullBulkString, SimpleString

from .base import BaseCommand
from .types import CommandType


class GetCommand(BaseCommand):
    def __init__(self, datastore: Datastore):
        self.datastore = datastore

    @property
    def name(self) -> CommandType:
        return CommandType.GET

    def execute(self, args: list) -> Any:
        if len(args) != 1:
            raise ValueError(f"{self.name} command requires exactly two argument")
        key = args[0]
        if key in self.datastore.data:
            return BulkString(
                length=len(self.datastore.data[key]), data=self.datastore.data[key]
            )
        else:
            return NullBulkString()
