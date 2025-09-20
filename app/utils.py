import time


def now_ms() -> int:
    """Return current time in epoch milliseconds (UTC)."""
    return int(time.time() * 1000)


def now_s() -> int:
    return int(time.time())
