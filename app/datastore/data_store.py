import asyncio
from asyncio import Condition, TimeoutError
from collections import defaultdict

from app.config.logging_config import setup_logging
from app.datastore.entry_value import BaseValue, ListValue, PrimitiveValue

logger = setup_logging()


class Datastore:
    def __init__(self):
        self.data = {}
        self.conditions = defaultdict(Condition)

    def set(self, key: str, value: BaseValue):
        self.data[key] = value

    def contains(self, key: str):
        logger.debug(f"Checking if key {key} is in data store")
        exists = key in self.data
        logger.debug(f"Key {key} exists: {exists}")
        return exists

    def get(self, key: str):
        value = self.data.get(key, None)
        logger.debug(f"Getting value for key {key}: {value}")
        return value

    def delete(self, key: str):
        logger.debug(f"Deleting key {key} from data store")
        del self.data[key]
        logger.debug(f"Key {key} deleted from data store")

    async def notify_push(self, key: str):
        condition = self.conditions[key]
        async with condition:
            condition.notify_all()

    async def wait_for_data(self, key: str, timeout: int):
        """
        Wait until list at `key` has an item.
        timeout:
        - >0 : block that many seconds
        - 0  : block indefinitely
        """
        cond = self.conditions[key]

        # Single check with cached result
        if self.contains(key):
            value = self.get(key)

            if isinstance(value, ListValue) and value.length() > 0:
                return key, self.get(key)
            elif isinstance(value, PrimitiveValue) and not value.is_expired():
                return key, self.get(key)

        timeout = None if timeout == 0 else timeout

        try:
            async with cond:
                while True:
                    await asyncio.wait_for(cond.wait(), timeout=timeout)
                    if self.contains(key):
                        value = self.get(key)
                        if (
                            value
                            and isinstance(value, ListValue)
                            and value.length() > 0
                        ):
                            return key, value
        except asyncio.TimeoutError:
            return None, None

    def __str__(self):
        return str(self.data)

    def __repr__(self):
        return repr(self.data)
