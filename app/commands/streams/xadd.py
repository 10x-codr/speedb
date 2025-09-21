from itertools import zip_longest

from app.commands.base import BaseCommand
from app.commands.command_types import CommandType
from app.datastore.data_store import Datastore
from app.datastore.stream import Stream
from app.resp.models import BulkString


class XAddCommand(BaseCommand):
    def __init__(self, datastore: Datastore):
        self.datastore = datastore

    @property
    def name(self) -> CommandType:
        return CommandType.XADD

    async def on_execute(self, args: list) -> BulkString:
        if len(args) < 2:
            raise ValueError(f"{self.name} command requires atleast two arguments")
        for arg in args:
            if not isinstance(arg, BulkString):
                raise ValueError(f"{self.name} command requires bulk string arguments")
        args = [arg.data for arg in args]
        key = args[0]
        stream_id = args[1]
        it = iter(args[2:])
        pairs = [(a,) if b is None else (a, b) for a, b in zip_longest(it, it)]
        fields = {a: b for a, b in pairs}
        if await self.datastore.contains(key):
            stream = await self.datastore.get(key)
            stream.xadd(fields, stream_id)
            if not isinstance(stream, Stream):
                raise ValueError(f"Key {key} is not a stream")
        else:
            stream = Stream()
            await self.datastore.set(key, stream)
        return BulkString(length=len(stream_id), data=stream_id)
