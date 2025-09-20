class Datastore:
    def __init__(self):
        self.data = {}

    def set(self, key: str, value: str):
        self.data[key] = value

    def get(self, key: str):
        return self.data[key]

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
