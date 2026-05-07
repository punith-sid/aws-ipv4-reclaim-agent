"""Centralized logging setup.

Uses :mod:`rich` for human-friendly console output when available, falling
back to the stdlib formatter otherwise. The CLI calls :func:`configure`
exactly once at startup; library users can call it themselves or wire up
their own handlers.
"""

from __future__ import annotations

import logging
import sys
from typing import Final

_LEVELS: Final = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
_DEFAULT_FORMAT: Final = "%(asctime)s %(levelname)-7s %(name)s: %(message)s"


def configure(level: str = "INFO") -> None:
    """Configure the root logger.

    Parameters
    ----------
    level:
        One of ``DEBUG``, ``INFO``, ``WARNING``, ``ERROR``, ``CRITICAL``.
        Anything else is coerced to ``INFO`` with a warning.
    """
    level = level.upper()
    if level not in _LEVELS:
        # Defer the warning until *after* basicConfig so it actually appears.
        bad, level = level, "INFO"
    else:
        bad = None

    try:
        from rich.logging import RichHandler

        handler: logging.Handler = RichHandler(
            rich_tracebacks=True,
            show_path=False,
            markup=False,
        )
        fmt = "%(message)s"
    except ImportError:  # pragma: no cover - rich is a hard dep, but be defensive
        handler = logging.StreamHandler(stream=sys.stderr)
        fmt = _DEFAULT_FORMAT

    logging.basicConfig(
        level=level,
        format=fmt,
        datefmt="%Y-%m-%dT%H:%M:%S%z",
        handlers=[handler],
        force=True,
    )

    if bad is not None:
        logging.getLogger(__name__).warning(
            "Unknown log level %r, falling back to INFO", bad
        )
