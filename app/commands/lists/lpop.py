from typing import Any

from app.commands.base import BaseCommand
from app.commands.command_types import CommandType
from app.datastore.data_store import Datastore
from app.datastore.entry_value import ListValue
from app.resp.models import Arrays, BulkString, NullBulkString


class LPopCommand(BaseCommand):
    def __init__(self, datastore: Datastore):
        self.datastore = datastore

    @property
    def name(self) -> CommandType:
        return CommandType.LPOP

    async def on_execute(self, args: list) -> Any:
        if len(args) > 3:
            raise ValueError(f"{self.name} command requires atmost two arguments")
        for arg in args:
            if not isinstance(arg, BulkString):
                raise ValueError(f"{self.name} command requires bulk string arguments")
        key = args[0].data

        if not await self.datastore.contains(key):
            return NullBulkString()
        array: ListValue = await self.datastore.get(key)
        if array.length() == 0:
            return NullBulkString()

        count = min(int(args[1].data), array.length()) if len(args) == 2 else 1

        popped_values = []
        for _ in range(count):
            popped_value = array.popleft()
            popped_values.append(popped_value)
        if len(popped_values) == 0:
            return NullBulkString()
        if len(popped_values) == 1:
            return BulkString(length=len(popped_values[0]), data=popped_values[0])
        else:
            return Arrays(
                count=len(popped_values),
                items=[
                    BulkString(length=len(value), data=value) for value in popped_values
                ],
            )
