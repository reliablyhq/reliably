import json
import logging
import logging.config
from datetime import datetime, timezone
from typing import Any, Callable, Dict

import orjson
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


def _json_dumps(
    log_record: logging.LogRecord,
    default: Callable,
    cls: json.JSONEncoder,
    indent: int | None,
    ensure_ascii: bool,
) -> str:
    return orjson.dumps(log_record, default=default).decode("utf-8")


def _generate_logger_config(settings: Settings) -> Dict[str, Any]:
    log_format = settings.LOG_FORMAT
    level = _get_log_level(settings.LOG_LEVEL)

    struct_fmt = DEFAULT_FMT
    if settings.OTEL_ENABLED:
        struct_fmt = DEFAULT_LOGGING_FORMAT

    disable_loggers()

    cfg = {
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
        },
        "loggers": {
            "": {"handlers": [], "level": level},
            "uvicorn.access": {
                "handlers": [],
                "propagate": False,
                "level": level,
            },
            "uvicorn.error": {
                "handlers": [],
                "propagate": False,
                "level": level,
            },
        },
    }

    if settings.LOG_STDOUT:
        cfg["handlers"]["stdout"] = {
            "level": level,
            "class": "logging.StreamHandler",
            "formatter": log_format,
        }

        for l in cfg["loggers"].values():
            l["handlers"].append("stdout")

    p = settings.LOG_FILE
    if p:
        cfg["handlers"]["file"] = {
            "level": level,
            "class": "logging.handlers.TimedRotatingFileHandler",
            "formatter": log_format,
            "filename": p,
            "when": "W0",
            "backupCount": 4,
        }

        for l in cfg["loggers"].values():
            l["handlers"].append("file")

    return cfg


def disable_loggers() -> None:
    """
    Disable a list of loggers that may leak data or are generally not
    useful.
    """
    # leaks data at DEBUG level
    # https://github.com/python-hyper/hpack/blob/master/src/hpack/hpack.py#L126
    lgr = logging.getLogger("hpack.hpack")
    lgr.setLevel(logging.CRITICAL)
    lgr.disabled = True

    lgr = logging.getLogger("hpack.table")
    lgr.setLevel(logging.CRITICAL)
    lgr.disabled = True
