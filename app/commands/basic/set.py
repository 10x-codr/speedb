from enum import Enum

from app.commands.base import BaseCommand
from app.commands.command_types import CommandType
from app.datastore.data_store import Datastore
from app.datastore.entry_value import PrimitiveValue
from app.resp.models import BulkString, NullBulkString, SimpleString
from app.utils import now_ms


class SetArgs(Enum):
    EX = "EX"
    PX = "PX"
    EXAT = "EXAT"
    PXAT = "PXAT"
    NX = "NX"
    XX = "XX"
    KEEPTTL = "KEEPTTL"
    GET = "GET"

    @staticmethod
    def is_enum(value: str) -> bool:
        try:
            SetArgs(value.upper())
            return True
        except ValueError:
            return False


class SetCommand(BaseCommand):
    EXPIRE_OPTIONS: set = {SetArgs.EX, SetArgs.PX, SetArgs.EXAT, SetArgs.PXAT}
    CONDITION_OPTIONS: set = {SetArgs.NX, SetArgs.XX}
    RETURN_OPTIONS = [SetArgs.GET]
    TTL_OPTIONS = [SetArgs.KEEPTTL]

    def __init__(self, datastore: Datastore):
        self.datastore = datastore

    @property
    def name(self) -> CommandType:
        return CommandType.SET

    async def on_execute(self, args: list) -> SimpleString:
        if len(args) < 2:
            raise ValueError(f"{self.name} command requires atlease two arguments.")
        for arg in args:
            if not isinstance(arg, BulkString):
                raise ValueError(f"{self.name} command requires bulk string arguments")

        args = [arg.data for arg in args]
        key, value = args[0], args[1]
        options = self.parse_options(args[2:])

        current_value_obj = self.datastore.get(key)
        new_value_obj = self.build_value(value, options, current_value_obj)

        if options[SetArgs.XX] and not current_value_obj:
            return NullBulkString()
        if options[SetArgs.NX] and current_value_obj:
            return current_value_obj if options[SetArgs.GET] else NullBulkString()

        await self.datastore.set(key, new_value_obj)
        return new_value_obj if options[SetArgs.GET] else self.ok_response()

    def build_value(
        self, value: str, options: dict, current: PrimitiveValue
    ) -> PrimitiveValue:
        expires_at = None
        if options[SetArgs.EX]:
            expires_at = now_ms() + (options[SetArgs.EX] * 1000)
        elif options[SetArgs.PX]:
            expires_at = now_ms() + options[SetArgs.PX]
        elif options[SetArgs.EXAT]:
            expires_at = options[SetArgs.EXAT]
        elif options[SetArgs.PXAT]:
            expires_at = options[SetArgs.PXAT]

        if not expires_at and options[SetArgs.KEEPTTL] and current:
            expires_at = current.get_expires_at()

        return PrimitiveValue(value, expires_at)

    def parse_options(self, args: list) -> dict:
        options = self.get_default_options()
        i = 0
        while i < len(args):
            arg = args[0]
            if not SetArgs.is_enum(arg):
                raise ValueError(
                    f"Invalid argument {arg} provided for command: {self.name}"
                )
            arg = SetArgs(arg.upper())

            if arg in self.EXPIRE_OPTIONS:
                if i + 1 >= len(args):
                    raise ValueError(
                        f"Argument {arg} provided for command: {self.name} is missing a value."
                    )

                if (
                    arg == SetArgs.EX
                    or arg == SetArgs.PX
                    or arg == SetArgs.EXAT
                    or arg == SetArgs.PXAT
                ):
                    options[arg] = int(args[i + 1])
                    i += 2
            else:
                options[arg] = True
                i += 1
        self.validate_options(options)
        return options

    def validate_options(self, options: dict) -> None:
        self.validate_expire_options(options)
        self.validate_condition_options(options)

    def validate_expire_options(self, options: dict) -> None:
        total_expire_options = 0
        prev = None
        for arg in self.EXPIRE_OPTIONS:
            if total_expire_options > 1:
                raise ValueError(
                    f"Invalid argument {prev} and {arg} provided for command: {self.name}"
                )
            if options[arg] is not None:
                total_expire_options += 1
                prev = arg

            if options[arg] and arg in [SetArgs.EX, SetArgs.PX]:
                if not self.is_positive_integer(options[arg]):
                    raise ValueError(
                        f"Invalid argument {options[arg]} provided for command: {self.name}"
                    )
            elif options[arg] and arg in [SetArgs.EXAT, SetArgs.PXAT]:
                if not self.is_positive_integer(options[arg]):
                    raise ValueError(
                        f"Invalid argument {options[arg]} provided for command: {self.name}"
                    )
                timestamp = (
                    int(options[arg]) * 1000
                    if arg == SetArgs.EXAT
                    else int(options[arg])
                )
                if not self.is_future_timestamp(timestamp):
                    raise ValueError(
                        f"Invalid argument {options[arg]} provided for command: {self.name}"
                    )

    def validate_condition_options(self, options: dict) -> None:
        if options[SetArgs.NX] and options[SetArgs.XX]:
            raise ValueError(
                f"Only one of {SetArgs.NX} and {SetArgs.XX} can be provided"
            )

    @staticmethod
    def get_default_options() -> dict:
        return {
            SetArgs.EX: None,
            SetArgs.PX: None,
            SetArgs.EXAT: None,
            SetArgs.PXAT: None,
            SetArgs.NX: False,
            SetArgs.XX: False,
            SetArgs.KEEPTTL: False,
            SetArgs.GET: False,
        }

    @staticmethod
    def is_positive_integer(s: str) -> bool:
        try:
            return int(s) > 0
        except ValueError:
            return False

    @staticmethod
    def is_future_timestamp(s: int) -> bool:
        try:
            return s > now_ms()
        except ValueError:
            return False

    def ok_response(self) -> SimpleString:
        return SimpleString("OK")
