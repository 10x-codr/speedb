import asyncio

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

BUF_SIZE = 4096

parser = RespParser()
datastore = Datastore()
command_registry = CommandRegistry()
command_registry.register(SetCommand(datastore))
command_registry.register(GetCommand(datastore))
command_registry.register(PingCommand())
command_registry.register(EchoCommand())
command_registry.register(RPushCommand(datastore))
command_processor = CommandProcessor(command_registry)


async def handle(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    addr = writer.get_extra_info("peername")
    print(f"Connected from {addr}")

    try:
        while data := await reader.read(BUF_SIZE):
            if not data:
                print(f"Client {addr} disconnected")
                break

            resp, _ = parser.parse(data)
            result: RespObject = command_processor.process_client_data(resp)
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


async def main():
    server = await asyncio.start_server(handle, "0.0.0.0", 6379)
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())
