from app.resp.models import BulkString, SimpleString


class RespSerializer:
    def __init__(self) -> None:
        pass

    def serialize(self, resp_object):
        print(f"Serializing object: {resp_object}")
        if isinstance(resp_object, BulkString):
            return f"${resp_object.length}\r\n{resp_object.data}\r\n".encode("utf-8")
        elif isinstance(resp_object, SimpleString):
            return f"+{resp_object.value}\r\n".encode("utf-8")
        else:
            raise ValueError(f"Serialize not supported for type: {type(resp_object)}")
