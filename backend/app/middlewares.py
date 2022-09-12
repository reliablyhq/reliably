from fastapi import FastAPI

from app.auth.middlewares import (
    register_middlewares as auth_register_middlewares,
)
from app.config import Settings

__all__ = ["configure_middlewares"]


def configure_middlewares(app: FastAPI, settings: Settings) -> None:
    auth_register_middlewares(app, settings)
