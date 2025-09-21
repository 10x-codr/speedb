from app.config.logging_config import setup_logging
from app.datastore.entry_value import EntryValue

logger = setup_logging()


class Datastore:
    def __init__(self):
        self.data = {}

    def set(self, key: str, value: EntryValue):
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

    def keys(self):
        keys = list(self.data.keys())
        logger.debug(f"Keys in data store: {keys}")
        return keys

    def values(self):
        values = list(self.data.values())
        logger.debug(f"Values in data store: {values}")
        return values

    def clear(self):
        logger.debug("Clearing data store")
        self.data.clear()
        logger.debug("Data store cleared")

    def __str__(self):
        return str(self.data)

    def __repr__(self):
        return repr(self.data)
