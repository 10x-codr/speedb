from app.commands.command_factory import CommandFactory
from app.commands.command_types import CommandType
from app.config.logging_config import setup_logging
from app.resp.models import Arrays, RespObject

logger = setup_logging()


class CommandProcessor:
    def __init__(self, command_factory: CommandFactory):
        self.command_factory: CommandFactory = command_factory

    async def process_client_data(self, resp_data) -> RespObject:
        if not isinstance(resp_data, Arrays):
            raise ValueError(f"Expected Arrays, got {type(resp_data)}")

        # Extract command and args
        count = resp_data.count
        items = resp_data.items

        if count == 0:
            raise ValueError("Expected at least one argument")

        command_name = items[0].data
        command_name = self.resolve_command_name(command_name)
        args = [x for x in items[1:]]
        command = self.command_factory.get_command(command_name)
        if not command:
            raise ValueError(f"Command for {command_name} not found")
        result = await command.execute(args)
        return result

    def resolve_command_name(self, command_name: str) -> CommandType:
        try:
            logger.debug(f"Resolving command name: {command_name}")
            command = CommandType(command_name.upper())
            logger.debug(f"Resolved command name: {command}")
            return command

        except ValueError:
            logger.debug(f"Command name {command_name} not found")
            return CommandType.UNKNOWN
