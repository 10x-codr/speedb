from app.commands.base import BaseCommand
from app.commands.basic.echo import EchoCommand
from app.commands.basic.get import GetCommand
from app.commands.basic.ping import PingCommand
from app.commands.basic.set import SetCommand
from app.commands.basic.type import TypeCommand
from app.commands.command_types import CommandType
from app.commands.lists.blpop import BLPOPCommand
from app.commands.lists.l_push import LPushCommand
from app.commands.lists.l_range import LRangeCommand
from app.commands.lists.llen import LLenCommand
from app.commands.lists.lpop import LPopCommand
from app.commands.lists.r_push import RPushCommand
from app.commands.streams.xadd import XAddCommand
from app.datastore.data_store import Datastore


class CommandFactory:
    def __init__(self, datastore: Datastore):
        self.datastore = datastore
        self.command_map = self._build_comman_map()

    def get_command(self, command_name: CommandType) -> BaseCommand:
        if command_name not in self.command_map:
            raise ValueError(f"Command {command_name} not found")
        return self.command_map[command_name]

    def _build_comman_map(self):
        return {
            CommandType.SET: SetCommand(self.datastore),
            CommandType.GET: GetCommand(self.datastore),
            CommandType.PING: PingCommand(),
            CommandType.ECHO: EchoCommand(),
            CommandType.RPUSH: RPushCommand(self.datastore),
            CommandType.LRANGE: LRangeCommand(self.datastore),
            CommandType.LPUSH: LPushCommand(self.datastore),
            CommandType.LLEN: LLenCommand(self.datastore),
            CommandType.LPOP: LPopCommand(self.datastore),
            CommandType.BLPOP: BLPOPCommand(self.datastore),
            CommandType.TYPE: TypeCommand(self.datastore),
            CommandType.XADD: XAddCommand(self.datastore),
        }
