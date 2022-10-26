from pathlib import Path

import trio
import typer

from .agent import agent_runner
from .config import Settings, get_settings
from .log import configure_logger
from .oltp import configure_instrumentation

cli = typer.Typer()


@cli.callback()
def main(
    config: Path = typer.Option(
        Path(typer.get_app_dir("reliably")) / "config.toml"
    ),
):
    Settings.Config.toml_file = config
    settings = get_settings()

    configure_logger(settings)

    if settings.otel and settings.otel.enabled:
        configure_instrumentation(settings)


@cli.command()
def agent() -> None:
    settings = get_settings()
    trio.run(agent_runner, settings)


if __name__ == "__main__":
    cli()
