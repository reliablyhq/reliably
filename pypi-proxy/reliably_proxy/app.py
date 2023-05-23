from fastapi import FastAPI

from reliably_proxy.config import Settings, get_settings
from reliably_proxy.database import create_db_engine
from reliably_proxy.proxy.service import router as download_router

__all__ = ["create_app"]


def create_app(env_file: str = ".env") -> FastAPI:
    """
    Factory to create and initialize our application.

    It should then be handed over to an ASGI server.
    """
    settings = get_settings(env_file)
    engine = create_db_engine(settings)

    app = FastAPI(redoc_url=None, openapi_url=None, docs_url=None)

    app.db_engine = engine  # type: ignore
    app.registry_base_url = settings.REGISTRY_URL  # type: ignore
    app.gcp_access_token = settings.GCP_ACCESS_TOKEN  # type: ignore
    app.public_base_url = settings.PUBLIC_BASE_URL  # type: ignore

    load_routers(app, settings)

    return app


def load_routers(app: FastAPI, settings: Settings) -> None:
    app.include_router(download_router)
