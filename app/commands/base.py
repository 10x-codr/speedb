"""
Base command handler class.
"""

from abc import ABC, abstractmethod
from typing import List, Any


class BaseCommand(ABC):
    """Base class for all Redis command handlers."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Command name (should be uppercase)."""
        pass

    @abstractmethod
    def execute(self, args: List[str]) -> Any:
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
