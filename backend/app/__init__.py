from fastapi import FastAPI

from app.config import get_settings
from app.database import create_db_engine
from app.log import configure_logging
from app.observability import instrument_app, setup_exporter
from app.routers import load_routers

__all__ = ["create_app"]


def create_app() -> FastAPI:
    """
    Factory to create and initialize our application.

    It should then be handed over to an ASGI server.
    """
    settings = get_settings()
    configure_logging(settings)
    engine = create_db_engine(settings)

    app = FastAPI()
    app.db_engine = engine  # type: ignore

    load_routers(app)

    if settings.OTEL_ENABLED:  # pragma: no cover
        instrument_app(app)
        setup_exporter(settings)

    return app
