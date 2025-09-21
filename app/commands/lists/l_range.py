from collections import deque
from itertools import islice
from typing import Tuple

from app.commands.base import BaseCommand
from app.commands.command_types import CommandType
from app.config.logging_config import setup_logging
from app.datastore.data_store import Datastore
from app.datastore.entry_value import ListValue
from app.resp.models import Arrays, BulkString

logger = setup_logging()


class LRangeCommand(BaseCommand):
    def __init__(self, datastore: Datastore):
        self.datastore = datastore

    @property
    def name(self) -> CommandType:
        return CommandType.LRANGE

    async def on_execute(self, args: list) -> Arrays:
        if len(args) != 3:
            raise ValueError(f"{self.name} command requires exactly 3 arguments")
        for arg in args:
            if not isinstance(arg, BulkString):
                raise ValueError(f"{self.name} command requires bulk string arguments")

        key = args[0].data
        start_raw = args[1].data
        stop_raw = args[2].data

        start = self._as_integer(start_raw)
        stop = self._as_integer(stop_raw)

        if not await self.datastore.contains(key):
            return Arrays(count=0, items=[])

        array = await self.datastore.get(key)
        if not isinstance(array, ListValue):
            raise ValueError(f"Key {key} is not a list value")

        n = array.length()
        if n == 0:
            return Arrays(count=0, items=[])

        # Normalize indices per Redis semantics
        s, e = self._normalize_indices(n, start, stop)

        # Empty range after normalization
        if s > e:
            return Arrays(count=0, items=[])

        logger.info(f"LRANGE {key} normalized to [{s}..{e}] over {n} items")
        array_value: deque = array.get_value()

        # islice stop is exclusive; add 1 for inclusive end
        sliced_items = list(islice(array_value, s, e + 1))

        items = [BulkString(length=len(item), data=item) for item in sliced_items]
        return Arrays(count=len(items), items=items)

    def _as_integer(self, arg: str) -> int:
        try:
            return int(arg)
        except ValueError:
            raise ValueError(
                f"For {self.name} command, argument {arg} is not an integer"
            )

    def _normalize_indices(
        self, n: int, start: int, stop: int
    ) -> Tuple[int, int]:  # Convert negatives
        if start < 0:
            start = n + start
        if stop < 0:
            stop = n + stop

        # Clamp to valid bounds
        start = max(0, min(start, n - 1))
        stop = max(0, min(stop, n - 1))

        return start, stop
