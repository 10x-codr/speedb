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

    async def set(self, key: str, value: BaseValue):
        self.data[key] = value

    async def contains(self, key: str):
        logger.debug(f"Checking if key {key} is in data store")
        exists = key in self.data
        logger.debug(f"Key {key} exists: {exists}")
        return exists

    async def get(self, key: str):
        value = self.data.get(key, None)
        logger.debug(f"Getting value for key {key}: {value}")
        return value

    async def delete(self, key: str):
        logger.debug(f"Deleting key {key} from data store")
        del self.data[key]
        logger.debug(f"Key {key} deleted from data store")

    async def keys(self):
        keys = list(self.data.keys())
        logger.debug(f"Keys in data store: {keys}")
        return keys

    async def values(self):
        values = list(self.data.values())
        logger.debug(f"Values in data store: {values}")
        return values

    async def clear(self):
        logger.debug("Clearing data store")
        self.data.clear()
        logger.debug("Data store cleared")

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
        if await self.contains(key):
            value = await self.get(key)

            if isinstance(value, ListValue) and value.length() > 0:
                return key, await self.get(key)
            elif isinstance(value, PrimitiveValue) and not value.is_expired():
                return key, await self.get(key)

        timeout = None if timeout == 0 else timeout

        try:
            async with cond:
                while True:
                    await asyncio.wait_for(cond.wait(), timeout=timeout)
                    if await self.contains(key):
                        value = await self.get(key)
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
