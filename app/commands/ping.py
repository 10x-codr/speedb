"""
PING command handler.
"""

from app.resp.models import SimpleString

from .base import BaseCommand
from .types import CommandType


class PingCommand(BaseCommand):
    @property
    def name(self) -> CommandType:
        return CommandType.PING

    async def on_execute(self, args: list) -> str:
        if len(args) == 0:
            return SimpleString(value="PONG")
        raise ValueError("wrong number of arguments for 'ping' command")
