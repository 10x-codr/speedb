from app.datastore import Datastore
from app.resp.models import BulkString, SimpleString

from .base import BaseCommand
from .types import CommandType


class SetCommand(BaseCommand):
    def __init__(self, datastore: Datastore):
        self.datastore = datastore

    @property
    def name(self) -> CommandType:
        return CommandType.SET

    def execute(self, args: list) -> SimpleString:
        if len(args) != 2:
            raise ValueError(f"{self.name} command requires exactly two argument")
        self.datastore.set(args[0], args[1])
        return SimpleString("OK")
