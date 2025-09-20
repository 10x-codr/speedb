import pytest

from ..echo import EchoCommand
from ..types import CommandType


def test_echo_command():
    command = EchoCommand()
    assert command.name == CommandType.ECHO
    assert command.execute(["hello"]) == "hello"
    with pytest.raises(ValueError):
        command.execute(["hello", "world"])
