from ..echo import EchoCommand
from ..ping import PingCommand
from ..registry import CommandRegistry
from ..types import CommandType


def test_registry():
    registry = CommandRegistry()
    assert registry.list_commands() == []
    registry.register(PingCommand())
    assert registry.list_commands() == [CommandType.PING]
    registry.register(EchoCommand())
    assert registry.list_commands() == [CommandType.PING, CommandType.ECHO]


def test_registry_get_handler():
    registry = CommandRegistry()
    ping_command = PingCommand()
    echo_command = EchoCommand()
    registry.register(ping_command)
    registry.register(echo_command)
    assert registry.get_handler(CommandType.PING) == ping_command
    assert registry.get_handler(CommandType.ECHO) == echo_command
    assert registry.get_handler(CommandType.UNKNOWN) is None


def test_registry_is_registered():
    registry = CommandRegistry()
    registry.register(PingCommand())
    registry.register(EchoCommand())
    assert registry.is_registered(CommandType.PING)
    assert registry.is_registered(CommandType.ECHO)
    assert not registry.is_registered(CommandType.UNKNOWN)
