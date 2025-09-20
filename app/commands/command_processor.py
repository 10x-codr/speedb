from app.commands.registry import CommandRegistry
from app.commands.types import CommandType
from app.resp.models import Arrays, RespObject


class CommandProcessor:
    def __init__(self, command_registry: CommandRegistry):
        self.command_registry = command_registry

    def process_client_data(self, resp_data) -> RespObject:
        if not isinstance(resp_data, Arrays):
            raise ValueError(f"Expected Arrays, got {type(resp_data)}")

        # Extract command and args
        count = resp_data.count
        items = resp_data.items

        if count == 0:
            raise ValueError("Expected at least one argument")

        command_name = items[0].data
        command_name = self.resolve_command_name(command_name)
        args = [x.data for x in items[1:]]

        print(f"Command name: {command_name}")
        print(f"Args: {args}")

        command_handler = self.command_registry.get_handler(command_name)
        if not command_handler:
            raise ValueError(f"Handler for {command_name} not found")
        result = command_handler.execute(args)
        print(f"Command handler result: {result}")
        return result

    def resolve_command_name(self, command_name: str) -> CommandType:
        try:
            return CommandType(command_name)
        except ValueError:
            return CommandType.UNKNOWN
