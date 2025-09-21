"""
ECHO command handler.
"""

from app.commands.base import BaseCommand
from app.commands.command_types import CommandType
from app.resp.models import BulkString


class EchoCommand(BaseCommand):
    @property
    def name(self) -> CommandType:
        return CommandType.ECHO

    async def on_execute(self, args: list) -> BulkString:
        if len(args) != 1:
            raise ValueError("echo command requires exactly one argument")
        if not isinstance(args[0], BulkString):
            raise ValueError("echo command requires a bulk string argument")
        return BulkString(length=len(args[0].data), data=args[0].data)
