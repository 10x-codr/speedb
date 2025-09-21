import logging
import os
import sys
from typing import Optional


def setup_logging(level: Optional[str] = None, log_format: Optional[str] = None):
    """
    Set up logging configuration for the Redis server.
    """
    # Get log level from environment variable or parameter
    if level is None:
        level = os.getenv("LOG_LEVEL", "INFO")

    if log_format is None:
        log_format = (
            "%(asctime)s - %(name)s - %(levelname)s - "
            "%(funcName)s:%(lineno)d - %(message)s"
        )

    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format=log_format,
        handlers=[logging.StreamHandler(sys.stdout)],
    )

    return logging.getLogger(__name__)
