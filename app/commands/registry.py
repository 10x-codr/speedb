# """
# Command registry for managing Redis commands.
# """

# from typing import Dict, Optional

# from app.config.logging_config import setup_logging

# from .base import BaseCommand
# from .types import CommandType

# logger = setup_logging()


# class CommandRegistry:
#     """Registry for managing Redis command handlers."""

#     def __init__(self):
#         self._handlers: Dict[CommandType, BaseCommand] = {}

#     def register(self, handler: BaseCommand) -> None:
#         """
#         Register a command handler.

#         Args:
#             handler: Command handler instance
#         """
#         self._handlers[handler.name] = handler

#     def get_command(self, command_name: CommandType) -> Optional[BaseCommand]:
#         """
#         Get a command handler by name.

#         Args:
#             command_name: Name of the command

#         Returns:
#             Command handler or None if not found
#         """

#         handler = self._handlers.get(command_name)
#         logger.debug(f"Handler for {command_name}: {handler}")
#         return handler

#     def is_registered(self, command_name: CommandType) -> bool:
#         """
#         Check if a command is registered.

#         Args:
#             command_name: Name of the command

#         Returns:
#             True if command is registered
#         """
#         return command_name in self._handlers

#     def list_commands(self) -> list[CommandType]:
#         """
#         List all registered command names.

#         Returns:
#             List of registered command names
#         """
#         return list(self._handlers.keys())
