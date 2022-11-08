import logging
import logging.config
from datetime import datetime, timezone
from typing import Any, Dict

import ujson
from opentelemetry.instrumentation.logging.constants import (
    DEFAULT_LOGGING_FORMAT,
)
from pydantic.json import pydantic_encoder
from pythonjsonlogger import jsonlogger

from .config import Settings

__all__ = ["configure_logging"]
DEFAULT_FMT = "%(asctime)s %(levelname)s %(module)s  %(message)s"


def configure_logging(settings: Settings) -> None:
    """
    Configure the application's logger.
    """
    cfg = _generate_logger_config(settings)
    logging.getLogger("uvicorn").handlers.clear()
    logging.config.dictConfig(cfg)


def _get_log_level(level: str) -> int:
    """
    Maps a string log level to its numeric counterpart.

    Defaults to `logging.NOTSET` otherwise.
    """
    if level == "DEBUG":
        return logging.DEBUG
    elif level == "INFO":
        return logging.INFO
    elif level == "WARNING":
        return logging.WARNING
    elif level == "ERROR":
        return logging.ERROR

    return logging.NOTSET


def _json_dumps(*args, **kwargs) -> str:  # type: ignore
    """
    ujson doesn't expose the `cls` argument in its `dumps` function
    so we drop it here before calling the function.
    """
    kwargs.pop("cls", None)
    return ujson.dumps(
        *args, escape_forward_slashes=False, **kwargs
    )  # type: ignore


class HighPrecisionDateTimeFormatter(logging.Formatter):
    converter = datetime.fromtimestamp  # type: ignore

    def formatTime(
        self, record: logging.LogRecord, datefmt: str | None = None
    ) -> str:
        ct = self.converter(record.created).replace(  # type: ignore
            tzinfo=timezone.utc
        )
        if datefmt:
            s = ct.strftime(datefmt)
        else:
            s = ct.isoformat()
        return s


class JsonHighPrecisionDateTimeFormatter(jsonlogger.JsonFormatter):
    converter = datetime.fromtimestamp  # type: ignore

    def formatTime(
        self, record: logging.LogRecord, datefmt: str | None = None
    ) -> str:
        ct = self.converter(record.created).replace(  # type: ignore
            tzinfo=timezone.utc
        )  # type: ignore
        if datefmt:
            s = ct.strftime(datefmt)
        else:
            s = ct.isoformat()
        return s


def _generate_logger_config(settings: Settings) -> Dict[str, Any]:
    log_format = settings.LOG_FORMAT
    level = _get_log_level(settings.LOG_LEVEL)

    struct_fmt = DEFAULT_FMT
    if settings.OTEL_ENABLED:
        struct_fmt = DEFAULT_LOGGING_FORMAT

    return {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "plain": {
                "class": "app.log.HighPrecisionDateTimeFormatter",
                "format": struct_fmt,
            },
            "json": {
                "()": "app.log.JsonHighPrecisionDateTimeFormatter",
                "fmt": struct_fmt,
                "json_default": pydantic_encoder,
                "json_serializer": _json_dumps,
                "json_indent": 0,
                "timestamp": True,
            },
        },
        "handlers": {
            "default": {
                "level": level,
                "class": "logging.StreamHandler",
                "formatter": log_format,
            }
        },
        "loggers": {
            "": {"handlers": ["default"], "level": level},
            "uvicorn.access": {
                "handlers": ["default"],
                "propagate": False,
                "level": level,
            },
            "uvicorn.error": {
                "handlers": ["default"],
                "propagate": False,
                "level": level,
            },
        },
    }
