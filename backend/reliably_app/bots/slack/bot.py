import logging
from typing import Any, Callable, cast

from slack_bolt.adapter.fastapi.async_handler import AsyncSlackRequestHandler
from slack_bolt.async_app import AsyncApp
from slack_bolt.error import BoltError, BoltUnhandledRequestError
from slack_bolt.oauth.async_oauth_flow import AsyncOAuthFlow
from slack_bolt.oauth.async_oauth_settings import AsyncOAuthSettings
from slack_bolt.request.async_request import AsyncBoltRequest
from slack_bolt.response import BoltResponse
from slack_sdk.oauth.installation_store import Installation

from reliably_app.bots.slack.stores import (
    SlackInstallationStore,
    SlackOAuthStateStore,
)
from reliably_app.config import Settings

__all__ = ["create_bot_app"]

logger = logging.getLogger("reliably_app")


def create_bot_app(settings: Settings) -> AsyncSlackRequestHandler:
    oauth_settings = AsyncOAuthSettings(
        client_id=settings.BOTS_SLACK_CLIENT_ID,
        client_secret=settings.BOTS_SLACK_CLIENT_SECRET,
        scopes=settings.BOTS_SLACK_SCOPES,
        installation_store=SlackInstallationStore(
            client_id=settings.BOTS_SLACK_CLIENT_ID
        ),
        state_store=SlackOAuthStateStore(30),
        install_path="/bots/slack/install",
        redirect_uri_path="/bots/slack/oauth_redirect",
    )

    app = AsyncApp(
        logger=logger,
        signing_secret=settings.BOTS_SLACK_SIGNING_SECRET,
        oauth_flow=ReliablyAsyncOAuthFlow(settings=oauth_settings),
    )
    app_handler = AsyncSlackRequestHandler(app)

    attach_handlers(app)

    return app_handler


def attach_handlers(app: AsyncApp) -> None:
    @app.event("app_mention")
    async def handle_app_mentions(
        body: Any, say: Callable, logger: logging.Logger
    ) -> Any:
        logger.info(body)
        await say("What's up?")

    @app.event("message")
    async def handle_message() -> None:
        pass


class ReliablyAsyncOAuthFlow(AsyncOAuthFlow):
    def get_org_id(self, request: AsyncBoltRequest) -> str:
        org_id = request.query.get("org")
        if not org_id:
            raise BoltUnhandledRequestError(
                request=request,
                current_response=BoltResponse(
                    status=400,
                    body="missing organization identifier in query parameters",
                ),
            )

        return org_id[0]

    async def issue_new_state(self, request: AsyncBoltRequest) -> str:
        org_id = self.get_org_id(request)
        return await self.settings.state_store.async_issue(org_id)

    async def store_installation(
        self, request: AsyncBoltRequest, installation: Installation
    ) -> None:
        state = request.query.get("state")
        if not state:
            raise BoltError()

        store = cast(SlackOAuthStateStore, self.settings.state_store)
        org_id = await store.get_org_id(state[0])
        if not org_id:
            raise BoltError()

        install_store = cast(
            SlackInstallationStore, self.settings.installation_store
        )
        await install_store.async_save(org_id, installation)
