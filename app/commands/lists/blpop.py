from typing import Any

from app.commands.base import BaseCommand
from app.commands.command_types import CommandType
from app.datastore.data_store import Datastore
from app.datastore.entry_value import ListValue
from app.resp.models import Arrays, BulkString, NullArray, NullBulkString


class BLPOPCommand(BaseCommand):
    def __init__(self, datastore: Datastore):
        self.datastore: Datastore = datastore

    @property
    def name(self) -> CommandType:
        return CommandType.BLPOP

    async def on_execute(self, args: list) -> Any:
        if len(args) > 2:
            raise ValueError(f"{self.name} command requires atmost two arguments")

        for arg in args:
            if not isinstance(arg, BulkString):
                raise ValueError(f"{self.name} command requires bulk string arguments")

        args = [arg.data for arg in args]
        key, timeout = args[0], float(args[1]) if len(args) == 2 else 0.0
        key, value = await self.datastore.wait_for_data(key, timeout)
        if key is None:
            return NullArray()
        if value is None:
            return NullBulkString()
        if not isinstance(value, ListValue):
            raise ValueError(f"Key {key} is not a list value")
        popped_value = value.popleft()

        return Arrays(
            count=2,
            items=[
                BulkString(length=len(key), data=key),
                BulkString(length=len(popped_value), data=popped_value),
            ],
        )
