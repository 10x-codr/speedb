import pytest

from ..ping import PingCommand
from ..types import CommandType


def test_ping_command():
    command = PingCommand()
    assert command.name == CommandType.PING
    assert command.execute([]) == "PONG"
    with pytest.raises(ValueError):
        command.execute(["hello"])
    with pytest.raises(ValueError):
        command.execute(["hello", "world"])
