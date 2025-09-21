from app.commands.base import BaseCommand
from app.commands.types import CommandType
from app.datastore import entry_value
from app.datastore.data_store import Datastore
from app.datastore.entry_value import EntryValue
from app.resp.models import Arrays, BulkString


class LRangeCommand(BaseCommand):
    def __init__(self, datastore: Datastore):
        self.datastore = datastore

    @property
    def name(self) -> CommandType:
        return CommandType.LRANGE

    def on_execute(self, args: list) -> Arrays:
        if len(args) != 3:
            raise ValueError(f"{self.name} command requires exactly 3 arguments")
        for arg in args:
            if not isinstance(arg, BulkString):
                raise ValueError(f"{self.name} command requires bulk string arguments")
        args = [arg.data for arg in args]
        key = args[0]
        start = self._as_integer(args[1])
        stop = self._as_integer(args[2])

        if not self.datastore.contains(key):
            return Arrays(count=0, items=[])

        value_obj: EntryValue = self.datastore.get(key)
        total_values = len(value_obj.get_value())
        if start >= total_values:
            return Arrays(count=0, items=[])
        if stop >= total_values:
            stop = total_values - 1

        items = value_obj.get_value()[start : stop + 1]
        items = [BulkString(length=len(item), data=item) for item in items]
        return Arrays(count=stop - start + 1, items=items)

    def _as_integer(self, arg: str) -> int:
        try:
            return int(arg)
        except ValueError:
            raise ValueError(
                f"For {self.name} command, argument {arg} is not an integer"
            )
