"""
ECHO command handler.
"""

from app.resp.models import BulkString

from .base import BaseCommand
from .types import CommandType


class EchoCommand(BaseCommand):
    @property
    def name(self) -> CommandType:
        return CommandType.ECHO

    def execute(self, args: list) -> BulkString:
        if len(args) != 1:
            raise ValueError("echo command requires exactly one argument")
        return BulkString(length=len(args[0]), data=args[0])
