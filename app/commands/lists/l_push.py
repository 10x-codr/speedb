from collections import deque
from typing import Any

from app.commands.base import BaseCommand
from app.commands.command_types import CommandType
from app.datastore.data_store import Datastore
from app.datastore.entry_value import ListValue
from app.resp.models import BulkString, Integer


class LPushCommand(BaseCommand):
    def __init__(self, datastore: Datastore):
        self.datastore = datastore

    @property
    def name(self) -> CommandType:
        return CommandType.LPUSH

    async def on_execute(self, args: list) -> Any:
        if len(args) < 2:
            raise ValueError(f"{self.name} command requires aleast two arguments")
        for arg in args:
            if not isinstance(arg, BulkString):
                raise ValueError(f"{self.name} command requires bulk string arguments")
        args = [arg.data for arg in args]
        key = args[0]

        if not self.datastore.contains(key):
            deque_value = deque(args[1:])
            array = ListValue(deque_value)
            self.datastore.set(key, array)
        else:
            array = self.datastore.get(key)
            if not isinstance(array, ListValue):
                raise ValueError(f"Key {key} is not a list value")
            array.extendleft(args[1:])
        # critical section is over, can safely switch context
        await self.datastore.notify_push(key)
        return Integer(value=array.length())
