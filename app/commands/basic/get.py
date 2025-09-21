from typing import Any

from app.commands.base import BaseCommand
from app.commands.command_types import CommandType
from app.config.logging_config import setup_logging
from app.datastore.data_store import Datastore
from app.datastore.entry_value import ListValue, PrimitiveValue
from app.resp.models import BulkString, NullBulkString

logger = setup_logging()


class GetCommand(BaseCommand):
    def __init__(self, datastore: Datastore):
        self.datastore = datastore

    @property
    def name(self) -> CommandType:
        return CommandType.GET

    async def on_execute(self, args: list) -> Any:
        if len(args) != 1:
            raise ValueError(f"{self.name} command requires exactly one argument")
        for arg in args:
            if not isinstance(arg, BulkString):
                raise ValueError(f"{self.name} command requires bulk string arguments")
        args = [arg.data for arg in args]
        key = args[0]
        if not await self.datastore.contains(key):
            logger.debug(f"Key {key} does not exist")
            return NullBulkString()
        if isinstance(await self.datastore.get(key), ListValue):
            raise ValueError(f"Key {key} is a list value")
        value_obj: PrimitiveValue = await self.datastore.get(key)

        if value_obj.is_expired():
            logger.debug(f"Key {key} is expired, deleting it")
            await self.datastore.delete(key)
            return NullBulkString()
        return BulkString(length=len(value_obj.get_value()), data=value_obj.get_value())
