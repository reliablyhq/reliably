import asyncio
from typing import Any, Dict

from alembic import context
from sqlalchemy import pool
from sqlalchemy.ext.asyncio.engine import (  # type: ignore
    async_engine_from_config,
)

from reliably_app.config import CommonSettings
from reliably_app.database import create_ssl_context, meta
from reliably_app.models import import_models

target_metadata = meta
import_models()

config = context.config
config.set_main_option(
    "file_template", "%%(year)d-%%(month).2d-%%(day).2d_%%(slug)s"
)


class MigrationSettings(CommonSettings):
    class Config:
        env_file: str = config.get_main_option("env_file")  # type: ignore
        env_file_encoding = "utf-8"


def engine_config(settings: MigrationSettings) -> Dict[str, Any]:
    cfg = {}

    if settings.DATABASE_WITH_SSL:
        cfg["connect_args"] = {
            "ssl": create_ssl_context(settings)  # type: ignore
        }

    return cfg


def include_object(  # type: ignore
    object, name, type_, reflected, compare_to  # type: ignore
) -> bool:
    return True


def do_run_migrations(connection) -> None:  # type: ignore
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        render_as_batch=True,
        include_object=include_object,
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations_online() -> None:
    # if part of a unit test, the engine is already set
    engine = context.config.attributes.get("connection", None)

    # otherwise, we create one as we are running a migration live
    if not engine:
        settings = MigrationSettings()
        config.set_main_option("sqlalchemy.url", str(settings.DATABASE_URL))
        engine = async_engine_from_config(
            config.get_section(config.config_ini_section),
            prefix="sqlalchemy.",
            poolclass=pool.NullPool,
            **engine_config(settings),
        )

    async with engine.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await engine.dispose()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""

    asyncio.run(run_async_migrations_online())


run_migrations_online()
