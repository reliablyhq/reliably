from fastapi import FastAPI

from reliably_app.background import run_background_tasks
from reliably_app.bots import initialize_bots
from reliably_app.config import get_settings
from reliably_app.database import create_db_engine
from reliably_app.log import configure_logging
from reliably_app.login import register_oauth_providers
from reliably_app.middlewares import configure_middlewares
from reliably_app.observability import instrument_app, setup_exporter
from reliably_app.routers import load_routers

__all__ = ["create_app"]


def create_app(env_file: str = ".env") -> FastAPI:
    """
    Factory to create and initialize our application.

    It should then be handed over to an ASGI server.
    """
    settings = get_settings(env_file)
    configure_logging(settings)
    engine = create_db_engine(settings)

    app = FastAPI(redoc_url=None, openapi_url=None, docs_url=None)
    app.db_engine = engine  # type: ignore

    if settings.BOTS_ENABLED:
        initialize_bots(app, settings)

    load_routers(app, settings)
    configure_middlewares(app, settings)
    register_oauth_providers(settings)

    if settings.OTEL_ENABLED:  # pragma: no cover
        setup_exporter(settings)
        instrument_app(app)

    run_background_tasks(app, settings)

    return app
