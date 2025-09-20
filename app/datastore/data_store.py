from app.datastore.entry_value import EntryValue


class Datastore:
    def __init__(self):
        self.data = {}

    def set(self, key: str, value: EntryValue):
        self.data[key] = value

    def contains(self, key: str):
        print(f"Checking if key {key} is in data store")
        return key in self.data

    def get(self, key: str):
        return self.data.get(key, None)

    def delete(self, key: str):
        del self.data[key]

    def keys(self):
        return list(self.data.keys())

    def values(self):
        return list(self.data.values())

    def clear(self):
        self.data.clear()

    def __str__(self):
        return str(self.data)

    def __repr__(self):
        return repr(self.data)
