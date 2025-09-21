import asyncio
import os

from app.commands.base import BaseCommand
from app.commands.blpop import BLPOPCommand
from app.commands.command_processor import CommandProcessor
from app.commands.echo import EchoCommand
from app.commands.get import GetCommand
from app.commands.l_push import LPushCommand
from app.commands.l_range import LRangeCommand
from app.commands.llen import LLenCommand
from app.commands.lpop import LPopCommand
from app.commands.ping import PingCommand
from app.commands.r_push import RPushCommand
from app.commands.registry import CommandRegistry
from app.commands.set import SetCommand
from app.commands.type import TypeCommand
from app.config.logging_config import setup_logging
from app.datastore.data_store import Datastore
from app.resp.models import RespObject, SimpleError
from app.resp.parser import RespParser
from app.resp.parsers.exceptions import InvalidEOF, InvalidFormat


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
        logger.info(f"Connected from {addr}")

        try:
            while data := await reader.read(self.buf_size):
                if not data:
                    logger.info(f"Client {addr} disconnected")
                    break

                try:
                    result = await self.process_client_data(data)
                    serialized_result = result.serialize()
                    logger.debug(f"Serialized result: {serialized_result}")
                    writer.write(serialized_result)
                    await writer.drain()
                except InvalidEOF:
                    # maybe the message is not comple
                    continue
                except InvalidFormat as e:
                    logger.exception(e)
                    # maybe the message is not complete
                    error_message = SimpleError(e.message)
                    writer.write(error_message.serialize())
                    await writer.drain()
                except Exception as e:
                    error_message = f"unknown error: {e}"
                    logger.exception(e)
                    simple_error = SimpleError(error_message)
                    writer.write(simple_error.serialize())
                    await writer.drain()

        finally:
            writer.close()
            await writer.wait_closed()

    async def process_client_data(self, data: bytes):
        resp, bytes_consumed = self.parser.parse(data)
        logger.debug(
            f"Data parsed successfully, data: {resp}, bytes consumed: {bytes_consumed}"
        )
        result: RespObject = await self.command_processor.process_client_data(resp)
        return result


async def test():
    data = b"*6\r\n$5\r\nRPUSH\r\n$8\r\nlist_key\r\n$1\r\na\r\n$1\r\nb\r\n$1\r\nc\r\n$1\r\nd\r\n$1\r\ne\r\n"
    result = await redis_server.process_client_data(data)
    logger.debug(f"Result: {result}")
    return result


if __name__ == "__main__":
    logger = setup_logging()
    datastore = Datastore()
    parser = RespParser()
    command_registry = CommandRegistry()
    command_registry.register(SetCommand(datastore))
    command_registry.register(GetCommand(datastore))
    command_registry.register(PingCommand())
    command_registry.register(EchoCommand())
    command_registry.register(RPushCommand(datastore))
    command_registry.register(LRangeCommand(datastore))
    command_registry.register(LPushCommand(datastore))
    command_registry.register(LLenCommand(datastore))
    command_registry.register(LPopCommand(datastore))
    command_registry.register(BLPOPCommand(datastore))
    command_registry.register(TypeCommand(datastore))
    command_processor = CommandProcessor(command_registry)
    redis_server = RedisServer(
        host="0.0.0.0",
        port=6379,
        buf_size=4096,
        datastore=datastore,
        parser=parser,
        command_processor=command_processor,
    )

    # asyncio.run(test())
    asyncio.run(redis_server.start())
