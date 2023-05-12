from fastapi import FastAPI

from app.config import get_settings
from app.database import create_db_engine
from app.log import configure_logging
from app.login import register_oauth_providers
from app.middlewares import configure_middlewares
from app.observability import instrument_app, setup_exporter
from app.onpremise import initialize_on_premise
from app.routers import load_routers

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

    load_routers(app, settings)
    configure_middlewares(app, settings)
    register_oauth_providers(settings)

    if settings.OTEL_ENABLED:  # pragma: no cover
        setup_exporter(settings)
        instrument_app(app)

    if settings.ON_PREMISE:
        @app.on_event("startup")
        async def init_on_prem():
            await initialize_on_premise(settings)

    return app
