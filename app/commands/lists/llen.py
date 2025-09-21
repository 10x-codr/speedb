from typing import Any

from app.commands.base import BaseCommand
from app.commands.command_types import CommandType
from app.datastore.data_store import Datastore
from app.resp.models import BulkString, Integer


class LLenCommand(BaseCommand):
    def __init__(self, datastore: Datastore):
        self.datastore = datastore

    @property
    def name(self) -> CommandType:
        return CommandType.LLEN

    async def on_execute(self, args: list) -> Any:
        if len(args) != 1:
            raise ValueError(f"{self.name} command requires exactly one argument")
        for arg in args:
            if not isinstance(arg, BulkString):
                raise ValueError(f"{self.name} command requires bulk string arguments")
        args = [arg.data for arg in args]
        key = args[0]
        if not await self.datastore.contains(key):
            return Integer(value=0)
        array = await self.datastore.get(key)
        return Integer(value=array.length())
