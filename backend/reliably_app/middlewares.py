from fastapi import FastAPI
from fastapi.middleware.gzip import GZipMiddleware
from starlette.datastructures import MutableHeaders
from starlette.types import Message, Receive, Scope, Send

from reliably_app.auth.middlewares import (
    register_middlewares as auth_register_middlewares,
)
from reliably_app.config import Settings

__all__ = ["configure_middlewares"]


def configure_middlewares(app: FastAPI, settings: Settings) -> None:
    auth_register_middlewares(app, settings)
    app.add_middleware(GZipMiddleware)
    app.add_middleware(CacheControlMiddleware)


class CacheControlMiddleware:
    def __init__(self, app: FastAPI) -> None:
        self.app = app

    async def __call__(
        self, scope: Scope, receive: Receive, send: Send
    ) -> None:
        if scope["type"] not in ["http", "websocket"]:
            await self.app(scope, receive, send)
            return

        async def send_wrapper(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                headers.append(
                    "Cache-Control", "private no-transform max-age=3600"
                )

            await send(message)

        await self.app(scope, receive, send_wrapper)
