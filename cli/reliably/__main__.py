from pathlib import Path

import typer

from .agent.plan import fetch_next_schedulable_plan
from .config import Settings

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
    fetch_next_schedulable_plan()


if __name__ == "__main__":
    cli()
