import importlib.resources
import os
import secrets
from importlib.metadata import metadata
from ipaddress import IPv4Address
from pathlib import Path

import orjson
import typer
import uvicorn
from pydantic import SecretStr

try:
    from rich.console import Console
    from rich.markdown import Markdown
    from rich.progress import Progress, SpinnerColumn, TextColumn
    from rich.prompt import Confirm, Prompt

    console = Console()
except ImportError:
    pass

from reliably_app.__version__ import __version__
from reliably_app.config import get_settings
from reliably_app.main import create_app

cli = typer.Typer()
db = typer.Typer()
config = typer.Typer()
doc = typer.Typer()


@cli.command()
def run(
    env_file: Path = typer.Option(
        Path(".env"), help="Path to the application .env file"
    ),
    host: str = typer.Option(
        os.getenv("RELIABLY_APP_HOST", "0.0.0.0"), help="IP to bind to"  # nosec
    ),
    port: int = typer.Option(
        int(os.getenv("RELIABLY_APP_PORT", 8090)), help="Port to bind to"
    ),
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


@cli.command(help="Display the current version")
def version() -> None:
    console.print(__version__)


@db.command()
def migrate(
    env_file: Path = typer.Option(
        Path(".env"), help="Path to the application .env file"
    ),
    revsion: str = "head",
) -> None:
    """
    Perform a database migration from its current revision
    """
    import alembic.command
    from alembic.config import Config as AlembicConfig

    from reliably_app import migrations

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
    ) as progress:
        progress.add_task(description="Processing...", total=None)

        c = AlembicConfig()
        d = Path(migrations.__file__).parent
        c.set_main_option("script_location", str(d))
        c.set_main_option("prepend_sys_path", str(d.parent.absolute()))
        c.set_main_option("env_file", str(env_file.absolute()))

        alembic.command.upgrade(c, "head")


@db.command()
def revision(
    env_file: Path = typer.Option(
        Path(".env"), help="Path to the application .env file"
    ),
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


@config.command()
def show(
    clear_secrets: bool = typer.Option(
        False, is_flag=True, help="Show secret values in clear text"
    )
) -> None:
    """
    Show current settings
    """
    settings = get_settings()
    for k, v in settings.dict().items():
        if isinstance(v, SecretStr):
            if clear_secrets:
                v = v.get_secret_value()
        else:
            v = orjson.dumps(v).decode("utf-8")
        console.print("{0}={1}".format(k, v))


@config.command()
def init(
    env_file: Path = typer.Option(
        Path(".env"), help="Path to the configuration file to write"
    ),
    interactive: bool = typer.Option(
        False, help="Let the command fill some of the configuration's value"
    ),
    profile: str = typer.Option("onpremise", show_choices=True, hidden=True),
) -> None:
    """
    Create a new .env with default settings
    """
    if env_file.exists():
        raise typer.BadParameter(
            f"File {env_file} already exists and will not be overriden"
        )

    with importlib.resources.path(
        "reliably_app.cli", f"default.{profile}.env"
    ) as p:
        if not p.absolute().is_file():
            console.print("Failed to locate profile template")
            raise typer.Exit(1)

        template = p.absolute().read_text()

        template = template.replace("<session_secret_key>", secrets.token_hex())
        template = template.replace("<db_secret_key>", secrets.token_hex())

        if interactive:
            hostname = Prompt.ask(
                "What's the hostname serving the Reliably application?",
                console=console,
                default="localhost:8090",
                show_default=True,
            )
            template = template.replace("<hostname>", hostname)

            dbuser = Prompt.ask(
                "What's the database username?",
                console=console,
            )
            template = template.replace("<dbuser>", dbuser)

            dbpassword = Prompt.ask(
                "What's the database user's password?",
                console=console,
            )
            template = template.replace("<dbpassword>", dbpassword)

            dbaddress = Prompt.ask(
                "What's the database hostname or address?",
                console=console,
            )
            template = template.replace("<dbaddress>", dbaddress)

            dbport = Prompt.ask(
                "What's the database port?",
                console=console,
                default="5432",
                show_default=True,
            )
            template = template.replace("<dbport>", dbport)

            dbname = Prompt.ask(
                "What's the database name?",
                console=console,
                default="reliably",
                show_default=True,
            )
            template = template.replace("<dbname>", dbname)

            defaultorg = Prompt.ask(
                "Provide the name of a default Reliably organization to create",
                console=console,
                default="My Org",
                show_default=True,
            )
            template = template.replace("<defaultorg>", defaultorg)

            if not Confirm.ask(f"Do you want to create {env_file}?"):
                raise typer.Exit(0)

        env_file.write_text(template)


cli.add_typer(config, name="config", help="Configuration managment")


@doc.command()
def show_readme() -> None:
    """
    Show application's basic readme
    """
    p = metadata("reliably-app")
    d = Markdown(p["description"], code_theme="github-dark")

    with console.pager():
        console.print(d)


cli.add_typer(doc, name="doc", help="Show basic documentation")


if __name__ == "__main__":
    cli()
