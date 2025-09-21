import asyncio

from app.commands.base import BaseCommand
from app.commands.command_processor import CommandProcessor
from app.commands.echo import EchoCommand
from app.commands.get import GetCommand
from app.commands.ping import PingCommand
from app.commands.r_push import RPushCommand
from app.commands.registry import CommandRegistry
from app.commands.set import SetCommand
from app.datastore.data_store import Datastore
from app.resp.models import RespObject
from app.resp.parser import RespParser
from app.resp.parsers.exceptions import InvalidEOF


class RedisServerBuilder:
    def __init__(self):
        self._host = "0.0.0.0"
        self._port = 6379
        self._buf_size = 4096

        def host(self, host: str):
            self._host = host
            return self

        def port(self, port: int):
            self._port = port
            return self

        def datastore(self, datastore: Datastore):
            self.datastore = datastore
            return self

        def buf_size(self, buf_size: int):
            self._buf_size = buf_size
            return self

        def parser(self, parser: RespParser):
            self.parser = parser
            return self

        def command_processor(self, command_processor: CommandProcessor):
            self.command_processor = command_processor
            return self

        def register_command(self, command: BaseCommand):
            self.command_registry.register(command)

        def build(self) -> RedisServer:
            return RedisServer(
                host=self._host,
                port=self._port,
                buf_size=self._buf_size,
                datastore=self.datastore,
                parser=self.parser,
                command_processor=self.command_processor,
            )


class RedisServer:
    def __init__(
        self,
        host: str,
        port: int,
        buf_size: int,
        datastore: Datastore,
        parser: RespParser,
        command_processor: CommandProcessor,
    ):
        self.host = host
        self.port = port
        self.buf_size = buf_size
        self.datastore = datastore
        self.parser = parser
        self.command_processor = command_processor

    async def start(self):
        self.server = await asyncio.start_server(self.handle, self.host, self.port)
        async with self.server:
            await self.server.serve_forever()

    async def handle(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        addr = writer.get_extra_info("peername")
        print(f"Connected from {addr}")

        try:
            while data := await reader.read(self.buf_size):
                if not data:
                    print(f"Client {addr} disconnected")
                    break

                resp, _ = self.parser.parse(data)
                result: RespObject = self.command_processor.process_client_data(resp)
                if result:
                    try:
                        serialized_result = result.serialize()
                        print(f"Serialized result: {serialized_result}")
                        writer.write(serialized_result)
                        await writer.drain()
                    except InvalidEOF:
                        continue
                    except Exception as e:
                        writer.write(b"-ERR unknown command\r\n")
                        await writer.drain()
                        continue

        except InvalidEOF as e:
            print(f"Invalid EOF: {e}")
        except Exception as e:
            print(f"Error: {e}")
        finally:
            writer.close()
            await writer.wait_closed()


if __name__ == "__main__":
    redis_server_builder = RedisServerBuilder()
    redis_server_builder.host("0.0.0.0")
    redis_server_builder.port(6379)
    redis_server_builder.buf_size(4096)
    redis_server_builder.datastore(Datastore())
    redis_server_builder.command_registry(CommandRegistry())
    redis_server_builder.parser(RespParser())
    redis_server_builder.command_processor(
        CommandProcessor(redis_server_builder.command_registry)
    )
    redis_server_builder.register_command(SetCommand(redis_server_builder.datastore))
    redis_server_builder.register_command(GetCommand(redis_server_builder.datastore))
    redis_server_builder.register_command(PingCommand())
    redis_server_builder.register_command(EchoCommand())
    redis_server_builder.register_command(RPushCommand(redis_server_builder.datastore))
    redis_server = redis_server_builder.build()
    asyncio.run(redis_server.start())
