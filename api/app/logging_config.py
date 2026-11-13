"""Structured logging pipeline.

Wires structlog and the stdlib `logging` root handler through the same
processor chain, so app code, uvicorn and libraries render consistently:
ConsoleRenderer in development, JSON everywhere else.
"""

import logging
import sys

import structlog
from structlog.types import EventDict, Processor, WrappedLogger

from app.config import Settings

_UVICORN_LOGGERS = ("uvicorn", "uvicorn.error", "uvicorn.access")
# HTTP clients log every request at INFO with the full URL, which can
# carry identifiers or tokens. Keep only their warnings and errors.
_HTTP_CLIENT_LOGGERS = ("httpx", "httpcore", "httpx2", "httpcore2")


def _drop_color_message(_: WrappedLogger, __: str, event_dict: EventDict) -> EventDict:
    # Uvicorn adds a pre-colored copy of its message via `extra`; it's redundant
    event_dict.pop("color_message", None)
    return event_dict


class _SkipHealthCheck(logging.Filter):
    """Drop access-log lines for the health endpoint, which platforms poll constantly."""

    def filter(self, record: logging.LogRecord) -> bool:
        return "/health" not in record.getMessage()


def configure_logging(settings: Settings) -> None:
    """Configure structlog and route stdlib logging through it.

    Idempotent: replaces existing handlers, so repeated calls
    (tests, hot reload) don't duplicate output.
    """
    shared_processors: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.stdlib.ExtraAdder(),
        _drop_color_message,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.StackInfoRenderer(),
    ]

    renderers: list[Processor]
    if settings.environment == "development":
        # ConsoleRenderer pretty-prints exceptions on its own
        renderers = [structlog.dev.ConsoleRenderer(colors=True)]
    else:
        renderers = [
            structlog.processors.dict_tracebacks,
            structlog.processors.JSONRenderer(),
        ]

    level = logging.getLevelNamesMapping()[settings.log_level]

    structlog.configure(
        processors=[*shared_processors, structlog.stdlib.ProcessorFormatter.wrap_for_formatter],
        wrapper_class=structlog.make_filtering_bound_logger(level),
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    formatter = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=shared_processors,
        processors=[structlog.stdlib.ProcessorFormatter.remove_processors_meta, *renderers],
    )
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level)

    # Uvicorn installs its own handlers; route its logs through ours instead
    for name in _UVICORN_LOGGERS:
        uvicorn_logger = logging.getLogger(name)
        uvicorn_logger.handlers.clear()
        uvicorn_logger.propagate = True

    access_logger = logging.getLogger("uvicorn.access")
    if not any(isinstance(f, _SkipHealthCheck) for f in access_logger.filters):
        access_logger.addFilter(_SkipHealthCheck())

    for name in _HTTP_CLIENT_LOGGERS:
        logging.getLogger(name).setLevel(logging.WARNING)
