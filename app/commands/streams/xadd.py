from itertools import zip_longest

from app.commands.base import BaseCommand
from app.commands.command_types import CommandType
from app.config.logging_config import setup_logging
from app.datastore.data_store import Datastore
from app.datastore.stream import Stream, StreamID
from app.resp.models import BulkString, SimpleError

logger = setup_logging()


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

        stream_exists = await self.datastore.contains(key)
        stream = await self.datastore.get(key) if stream_exists else Stream()

        stream_id_obj = StreamID(
            int(stream_id.split("-")[0]), int(stream_id.split("-")[1])
        )
        stream_id_obj, error_message = stream.xadd(fields, stream_id_obj)

        if error_message:
            return SimpleError(error_message)

        if not stream_exists:
            await self.datastore.set(key, stream)

        return BulkString(length=len(str(stream_id_obj)), data=stream_id_obj)
