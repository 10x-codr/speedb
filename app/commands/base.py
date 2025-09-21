"""
Base command handler class.
"""

from abc import ABC, abstractmethod
from typing import Any, List

from app.config.logging_config import setup_logging

logger = setup_logging()


class BaseCommand(ABC):
    """Base class for all Redis command handlers."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Command name (should be uppercase)."""
        pass

    async def execute(self, args: List[str]) -> Any:
        logger.debug(f"Executing {self.name} command with args: {args}")
        result = await self.on_execute(args)
        logger.debug(f"Command handler result: {result}")
        return result

    @abstractmethod
    async def on_execute(self, args: List[str]) -> Any:
        """
        Execute the command with given arguments.

        Args:
            args: List of command arguments

        Returns:
            Command result

        Raises:
            ValueError: If arguments are invalid
        """
        pass
