import logging
import os
import ssl
import tempfile
from typing import Callable, Dict

import orjson
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    create_async_engine,
)
from sqlalchemy.orm import Bundle, registry, sessionmaker
from sqlalchemy.orm.decl_api import DeclarativeMeta
from sqlalchemy.schema import MetaData

from reliably_app.config import Settings

__all__ = [
    "create_db_engine",
    "create_connect_args",
    "create_ssl_context",
    "Base",
    "DictBundle",
]


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
    class_=AsyncSession,
)
meta = MetaData(
    naming_convention={
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s",
    }
)

mapper_registry = registry(metadata=meta)
logger = logging.getLogger("reliably_app")


class Base(metaclass=DeclarativeMeta):
    __abstract__ = True
    registry = mapper_registry
    metadata = mapper_registry.metadata
    __init__ = mapper_registry.constructor


def _json_dumps(*args, **kwargs) -> str:  # type: ignore[no-untyped-def]
    return orjson.dumps(*args, **kwargs).decode("utf-8")


def create_db_engine(settings: Settings) -> AsyncEngine:
    """
    Initialize the SQLAlchemy engine and bind it to the session factory.
    """
    sslctx = create_ssl_context(settings)
    engine = create_async_engine(
        settings.DATABASE_URL,
        pool_pre_ping=True,
        future=True,
        echo=False,
        json_deserializer=orjson.loads,
        json_serializer=_json_dumps,
        connect_args={"ssl": sslctx},
    )

    SessionLocal.configure(bind=engine)
    return engine


def create_connect_args(settings: Settings) -> Dict[str, str | None]:
    """
    Initialize the database connection args, notably with TLS parameters
    if enabled with `DATABASE_WITH_SSL`.
    """
    connect_args = {}
    logger.info(f"Connecting to database: {settings.DATABASE_WITH_SSL}")
    if settings.DATABASE_WITH_SSL:
        connect_args["sslcert"] = get_or_make_file(
            settings.DATABASE_SSL_CLIENT_CERT_FILE
        )
        connect_args["sslkey"] = get_or_make_file(
            settings.DATABASE_SSL_CLIENT_KEY_FILE
        )
        connect_args["sslrootcert"] = get_or_make_file(
            settings.DATABASE_SSL_SERVER_CA_FILE
        )

        connect_args["sslmode"] = "allow"
        if connect_args["sslcert"] and not connect_args["sslrootcert"]:
            connect_args["sslmode"] = "require"
        if connect_args["sslcert"] and connect_args["sslrootcert"]:
            connect_args["sslmode"] = "verify-ca"

    hostaddr = settings.DATABASE_HOSTADDR
    if hostaddr:
        connect_args["hostaddr"] = hostaddr

    return connect_args


def create_ssl_context(settings: Settings) -> ssl.SSLContext | None:
    """
    Create a SSL context if enabled with `DATABASE_WITH_SSL`, appropriate
    for the PotsgreSQL driver.
    """
    if not settings.DATABASE_WITH_SSL:
        return None

    chain_file = get_or_make_file(settings.DATABASE_SSL_SERVER_CA_FILE)
    ctx = ssl.create_default_context(ssl.Purpose.SERVER_AUTH, cafile=chain_file)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    crt_file = get_or_make_file(settings.DATABASE_SSL_CLIENT_CERT_FILE)
    key_file = get_or_make_file(settings.DATABASE_SSL_CLIENT_KEY_FILE)
    if crt_file and key_file:
        ctx.verify_mode = ssl.CERT_REQUIRED
        ctx.load_cert_chain(certfile=crt_file, keyfile=key_file)
        ctx.check_hostname = False

    return ctx


def get_or_make_file(candidate: str | None) -> str | None:
    """
    Candidate can be the path to a file or the content of the file. In that
    latter case, we create a temporary file, write the content and return
    its path.
    """
    if not candidate:
        return None

    if not os.path.isfile(candidate):
        with tempfile.NamedTemporaryFile(delete=False) as f:
            f.write(candidate.encode("utf-8"))
            f.seek(0)
            logger.info(f"Wrote file to {f.name}")
            return f.name
    return candidate


# https://docs.sqlalchemy.org/en/14/orm/loading_columns.html#column-bundles
class DictBundle(Bundle):
    def create_row_processor(  # type: ignore
        self, query, procs, labels  # type: ignore
    ) -> Callable:
        def proc(row):  # type: ignore
            return dict(zip(labels, (proc(row) for proc in procs)))

        return proc
