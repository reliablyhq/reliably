import asyncio
import base64
import importlib.resources
import os
import secrets
import shutil
import string
from importlib.metadata import metadata
from ipaddress import IPv4Address
from pathlib import Path
from urllib.parse import urlparse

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

from reliably_app import account, hasher
from reliably_app.__version__ import __version__
from reliably_app.cli.pidfile import pidfile, terminate_running_server
from reliably_app.config import get_settings
from reliably_app.database import AsyncSession, create_db_engine
from reliably_app.main import create_app

cli = typer.Typer()
db = typer.Typer()
config = typer.Typer()
doc = typer.Typer()
system = typer.Typer()
systemd = typer.Typer()
user = typer.Typer()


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
    pid_file_path: Path = typer.Option(
        Path(f"/run/user/{os.getuid()}/reliably.pid"),
        help="Pidfile to track the process",
    ),
    pid_file: bool = typer.Option(
        True,
        is_flag=True,
        help="Enable/disable the pidfile",
    ),
) -> None:
    """
    Run the application and server until a signal is received
    (SIGINT, SIGTERM...)
    """
    app = create_app(str(env_file.absolute()))

    try:
        with pidfile(pid_file_path, pid_file):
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
    except IOError as x:
        console.print(str(x))


@cli.command()
def stop(
    pid_file_path: Path = typer.Option(
        Path(f"/run/user/{os.getuid()}/reliably.pid"),
        help="Pidfile tracking the process",
    )
) -> None:
    console.print("Terminating process...")
    terminate_running_server(pid_file_path)


@cli.command(help="Display the current version")
def version() -> None:
    console.print(__version__)


@db.command()
def migrate(
    env_file: Path = typer.Option(
        Path(".env"), help="Path to the application .env file"
    ),
    revision: str = "head",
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
    for k, v in settings.model_dump().items():
        if isinstance(v, SecretStr):
            if clear_secrets:
                v = v.get_secret_value()
        elif isinstance(v, Path):
            v = str(v)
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
        template = template.replace(
            "<db_secret_key>",
            base64.b64encode(secrets.token_bytes(32)).decode("utf-8"),
        )

        if interactive:
            domain = Prompt.ask(
                "What's the domain serving the Reliably application?",
                console=console,
                default="localhost:8090",
                show_default=True,
            )
            template = template.replace("<domain>", domain)

            choice_service_host = f"https://{domain}"
            service_host = Prompt.ask(
                "What's the URL to communicate back from plans?",
                console=console,
                default=choice_service_host,
                show_default=True,
            )
            if service_host == choice_service_host:
                template = template.replace("<cli_service_host>", "")
                template = template.replace("<cli_host>", "")
            else:
                template = template.replace(
                    "# CLI_RELIABLY_SERVICE_HOST=<cli_service_host>",
                    f"CLI_RELIABLY_SERVICE_HOST={service_host}",
                )
                parsed = urlparse(service_host)
                template = template.replace(
                    "# CLI_RELIABLY_HOST=<cli_host>",
                    f"CLI_RELIABLY_HOST={parsed.netloc}",
                )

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


@systemd.command()
def create_unit_service(
    working_directory: Path = typer.Option(
        help="Directory where to launch Reliably from"
    ),
    env_file: Path = typer.Option(
        Path(".env"), help="Env file path, relative to the working directory"
    ),
    host: str = typer.Option("0.0.0.0", help="IP to bind to"),  # nosec
    port: int = typer.Option(8090, help="Port to bind to"),
    user_id: int = typer.Option(
        os.getuid(), help="The user ID to run the process as"
    ),
    group_id: int = typer.Option(
        os.getgid(), help="The group ID to run the process into"
    ),
) -> None:
    """
    Install systemd files
    """
    bin_path = shutil.which("reliably-server")
    if not bin_path:
        raise RuntimeError("failed to locate 'reliably-server' in your PATH")

    with importlib.resources.path("reliably_app.cli", "reliably.service") as p:
        unit = p.read_text()

        unit = unit.replace(
            "<reliably-working-directory>", str(working_directory.absolute())
        )
        unit = unit.replace("<reliably-env-file>", str(env_file))
        unit = unit.replace("<reliably-absolute-path>", bin_path)
        unit = unit.replace("<reliably-user>", str(user_id))
        unit = unit.replace("<reliably-group>", str(group_id))
        unit = unit.replace("<host>", host)
        unit = unit.replace("<port>", str(port))

        Path("reliably.service").write_text(unit)

        console.print(
            """
1. Create a link to the reliably.service file in /etc/systemd/system
           
    sudo cp reliably.service /etc/systemd/system/reliably.service

2. Enable this service:

    sudo systemctl enable reliably.service

3. Reload all unit:

    sudo systemctl daemon-reload

4. Start the service:

     sudo systemctl start reliably.service

4. Check its status:

    systemctl status reliably.service

5. Tail its logs:

    journalctl -fexu reliably.service

The service is configured to restart on failures and run after you log out.

You can stop the service as follows:

     sudo systemctl stop reliably.service

And disable the service like this:

    sudo systemctl disable reliably.service
        """  # noqa E501
        )


system.add_typer(systemd, name="systemd", help="Systemd management")
cli.add_typer(system, name="system", help="System information and commands")


@user.command()
def reset_password(
    email: str,
    password: str = typer.Option(
        None, help="Password to use. If not set, autogenerate a password"
    ),
    env_file: Path = typer.Option(
        Path(".env"), help="Path to the configuration file"
    ),
) -> None:
    if not password:
        alphabet = string.ascii_letters + string.digits + "-+_!@#$%^&*.,?"
        password = "".join(secrets.choice(alphabet) for i in range(12))

    async def update() -> None:
        settings = get_settings(str(env_file.absolute()))
        engine = create_db_engine(settings)

        async with AsyncSession(bind=engine) as db:
            if await account.crud.get_user_by_email(db, email) is None:
                console.print("Unknown user")
                raise typer.Exit(1)

            await account.crud.reset_password(db, email, hasher.hash(password))

    asyncio.run(update())

    console.print(f"New password: {password}")


cli.add_typer(user, name="user", help="Users management")


if __name__ == "__main__":
    cli()
