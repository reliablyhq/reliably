import os
from ipaddress import IPv4Address
from pathlib import Path

import typer
import uvicorn

from reliably_app.main import create_app

cli = typer.Typer()
db = typer.Typer()


@cli.command()
def run(
    env_file: Path = Path(".env"),
    host: str = os.getenv("RELIABLY_APP_HOST", "0.0.0.0"),  # nosec
    port: int = int(os.getenv("RELIABLY_APP_PORT", 8090)),
) -> None:
    """
    Run the application and server until a signal is received (SIGINT...)
    """
    app = create_app(str(env_file.absolute()))

    uvicorn.run(
        app,
        host=str(IPv4Address(host)),
        port=port,
        ws="none",
        proxy_headers=True,
        server_header=False,
        access_log=True,
        log_config=None,
        forwarded_allow_ips="*",
    )


@db.command()
def migrate(
    env_file: Path = Path(".env"),
    revsion: str = "head",
) -> None:
    """
    Perform a database migration from its current revision
    """
    import alembic.command
    from alembic.config import Config as AlembicConfig

    from reliably_app import migrations

    c = AlembicConfig()
    d = Path(migrations.__file__).parent
    c.set_main_option("script_location", str(d))
    c.set_main_option("prepend_sys_path", str(d.parent.absolute()))
    c.set_main_option("env_file", str(env_file.absolute()))

    alembic.command.upgrade(c, "head")


@db.command()
def revision(
    env_file: Path = Path(".env"),
) -> None:
    """
    Print the current database migration revision
    """
    import alembic.command
    from alembic.config import Config as AlembicConfig

    from reliably_app import migrations

    c = AlembicConfig()
    d = Path(migrations.__file__).parent
    c.set_main_option("script_location", str(d))
    c.set_main_option("prepend_sys_path", str(d.parent.absolute()))
    c.set_main_option("env_file", str(env_file.absolute()))

    alembic.command.current(c)


cli.add_typer(db, name="db", help="Database commands")


if __name__ == "__main__":
    cli()
