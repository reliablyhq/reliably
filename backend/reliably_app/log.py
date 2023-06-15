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

from reliably_app.config import Settings

try:
    import rich  # noqa

    HAS_RICH = True
except ImportError:
    HAS_RICH = False


__all__ = ["configure_logging"]
DEFAULT_FMT = "%(asctime)s %(levelname)s %(module)s  %(message)s"
DEFAULT_RICH_FMT = "%(message)s"
logger = logging.getLogger("reliably_app")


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
    app_file_log_level = _get_log_level(settings.APPLICATION_LOG_FILE_LEVEL)

    struct_fmt = struct_file_format = DEFAULT_FMT
    if settings.OTEL_ENABLED:
        struct_fmt = struct_file_format = DEFAULT_LOGGING_FORMAT

    handler_class = "logging.StreamHandler"
    if settings.ON_PREMISE and HAS_RICH:
        handler_class = "rich.logging.RichHandler"
        struct_fmt = DEFAULT_RICH_FMT

    disable_loggers()

    cfg = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "plain": {
                "class": "reliably_app.log.HighPrecisionDateTimeFormatter",
                "format": struct_fmt,
            },
            "json": {
                "()": "reliably_app.log.JsonHighPrecisionDateTimeFormatter",
                "fmt": struct_fmt,
                "json_default": pydantic_encoder,
                "json_serializer": _json_dumps,
                "json_indent": 0,
                "timestamp": True,
            },
            "plain_file": {
                "class": "reliably_app.log.HighPrecisionDateTimeFormatter",
                "format": struct_file_format,
            },
            "access_plain_file": {
                "class": "reliably_app.log.HighPrecisionDateTimeFormatter",
                "format": "%(message)s",
            },
            "json_file": {
                "()": "reliably_app.log.JsonHighPrecisionDateTimeFormatter",
                "fmt": struct_file_format,
                "json_default": pydantic_encoder,
                "json_serializer": _json_dumps,
                "json_indent": 0,
                "timestamp": True,
            },
            "access_json_file": {
                "()": "reliably_app.log.JsonHighPrecisionDateTimeFormatter",
                "fmt": struct_file_format,
                "json_default": pydantic_encoder,
                "json_serializer": _json_dumps,
                "json_indent": 0,
                "timestamp": True,
            },
        },
        "handlers": {},
        "loggers": {
            "reliably_app": {"handlers": [], "level": logging.DEBUG},
            "uvicorn.access": {
                "handlers": [],
                "propagate": False,
                "level": logging.INFO,
            },
            "uvicorn.error": {
                "handlers": [],
                "propagate": False,
                "level": level,
            },
        },
    }

    if settings.APPLICATION_LOG_STDOUT:
        cfg["handlers"]["app-stdout"]: Dict = {  # type: ignore
            "level": level,
            "class": handler_class,
            "formatter": log_format,
        }

        if settings.ON_PREMISE and HAS_RICH:
            cfg["handlers"]["app-stdout"]["rich_tracebacks"] = True  # type: ignore  # noqa

        cfg["loggers"]["reliably_app"]["handlers"].append("app-stdout")  # type: ignore  # noqa
        cfg["loggers"]["uvicorn.error"]["handlers"].append("app-stdout")  # type: ignore  # noqa

    p = settings.APPLICATION_LOG_FILE
    if p:
        cfg["handlers"]["app-file"]: Dict = {  # type: ignore
            "level": app_file_log_level,
            "class": "logging.handlers.TimedRotatingFileHandler",
            "formatter": f"{settings.LOG_FORMAT}_file",
            "filename": p,
            "when": "W0",
            "backupCount": 4,
        }

        cfg["loggers"]["reliably_app"]["handlers"].append("app-file")  # type: ignore  # noqa
        cfg["loggers"]["uvicorn.error"]["handlers"].append("app-file")  # type: ignore  # noqa

    if settings.ACCESS_LOG_STDOUT:
        cfg["handlers"]["access-stdout"]: Dict = {  # type: ignore
            "level": logging.INFO,
            "class": handler_class,
            "formatter": log_format,
        }

        if settings.ON_PREMISE and HAS_RICH:
            cfg["handlers"]["access-stdout"]["rich_tracebacks"] = True  # type: ignore  # noqa

        cfg["loggers"]["uvicorn.access"]["handlers"].append("access-stdout")  # type: ignore  # noqa

    p = settings.ACCESS_LOG_FILE
    if p:
        cfg["handlers"]["access-file"]: Dict = {  # type: ignore
            "level": logging.INFO,
            "class": "logging.handlers.TimedRotatingFileHandler",
            "formatter": f"access_{settings.ACCESS_LOG_LOG_FORMAT}_file",
            "filename": p,
            "when": "W0",
            "backupCount": 4,
        }

        cfg["loggers"]["uvicorn.access"]["handlers"].append("access-file")  # type: ignore  # noqa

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
