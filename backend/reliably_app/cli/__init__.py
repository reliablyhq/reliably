import os
from ipaddress import IPv4Address
from pathlib import Path

import typer
import uvicorn

from reliably_app.main import create_app

cli = typer.Typer()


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


if __name__ == "__main__":
    cli()
