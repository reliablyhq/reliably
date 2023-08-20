import logging
from dataclasses import dataclass

from fastapi import APIRouter, FastAPI
from slack_bolt.adapter.fastapi.async_handler import AsyncSlackRequestHandler

from reliably_app.bots.slack.bot import create_bot_app as create_slack_bot
from reliably_app.bots.slack.service import router as slack_router
from reliably_app.config import Settings

__all__ = ["initialize_bots", "bots_router"]

logger = logging.getLogger("reliably_app")


@dataclass
class Bots:
    slack_enabled: bool = False
    slack: AsyncSlackRequestHandler | None = None


def initialize_bots(app: FastAPI, settings: Settings) -> None:
    bots = Bots()

    @app.on_event("startup")
    def start_bots() -> None:
        if settings.BOTS_SLACK_ENABLED:
            logger.debug("Starting Slack Bot")
            handler = create_slack_bot(settings)
            bots.slack_enabled = True
            bots.slack = handler

    @app.on_event("shutdown")
    def stop_bots() -> None:
        bots.slack_enabled = False
        bots.slack = None

    app.bots = bots  # type: ignore


def bots_router() -> APIRouter:
    router = APIRouter(prefix="/bots")
    router.include_router(slack_router)

    return router
