from pathlib import Path

import trio
import typer

from .agent import agent_runner
from .config import Settings, get_settings
from .log import configure_logger

cli = typer.Typer()


@cli.callback()
def main(
    config: Path = typer.Option(
        Path(typer.get_app_dir("reliably")) / "config.toml"
    ),
):
    Settings.Config.toml_file = config


@cli.command()
def agent() -> None:
    settings = get_settings()
    configure_logger(settings)
    trio.run(agent_runner, settings)


if __name__ == "__main__":
    cli()
