"""
Module: logging_config.py

Responsibility:
Central logging configuration for the OCES application.

Why central configuration?
- Consistent log format across the whole program.
- Easy to switch log level (DEBUG vs INFO) for development vs demo/pitch.
- Avoids scattered logging.basicConfig(...) calls.

Important:
- This module should be called once at application startup (CLI entrypoint).
"""

from __future__ import annotations

import logging
from typing import Optional


def configure_logging(level: int = logging.INFO, log_file: Optional[str] = None) -> None:
    """
    Configure Python's logging.

    Parameters
    ----------
    level:
        Logging level, e.g. logging.INFO or logging.DEBUG.
    log_file:
        Optional filepath. If provided, logs are also written to this file.

    Notes
    -----
    - If `log_file` is None, we log only to the console via StreamHandler.
    - The chosen format is readable and contains time, level, logger name, and message.
    """
    handlers = [logging.StreamHandler()]

    if log_file is not None:
        handlers.append(logging.FileHandler(log_file, encoding="utf-8"))

    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=handlers,
    )
