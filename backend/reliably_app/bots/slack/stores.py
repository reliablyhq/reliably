import logging
import secrets
from datetime import datetime, timedelta, timezone
from logging import Logger

import sqlalchemy
from slack_sdk.oauth.installation_store.async_installation_store import (
    AsyncInstallationStore,
)
from slack_sdk.oauth.installation_store.models.bot import Bot
from slack_sdk.oauth.installation_store.models.installation import Installation
from slack_sdk.oauth.state_store.async_state_store import AsyncOAuthStateStore
from sqlalchemy import and_, delete, desc, insert, select, update

from reliably_app.bots.slack.models import SlackBot, SlackInstalls
from reliably_app.database import SessionLocal

__all__ = ["SlackInstallationStore"]

reliably_logger = logging.getLogger("reliably_app")


class SlackOAuthStateStore(AsyncOAuthStateStore):
    def __init__(
        self,
        expiration_seconds: int,
    ):
        self.expiration_seconds = expiration_seconds

    @property
    def logger(self) -> Logger:
        return reliably_logger

    async def async_issue(self, org_id: str) -> str:
        state: str = secrets.token_hex(16)
        now = datetime.now().astimezone(tz=timezone.utc) + timedelta(
            seconds=self.expiration_seconds
        )
        async with SessionLocal() as session:
            await session.execute(
                insert(SlackBot),
                {"state": state, "expire_at": now, "org_id": org_id},
            )
            await session.commit()
        return state

    async def async_consume(self, state: str) -> bool:
        try:
            now = datetime.now().astimezone(tz=timezone.utc)
            async with SessionLocal() as session:
                c = SlackBot.c
                query = select(SlackBot).where(
                    and_(c.state == state, c.expire_at > now)
                )
                result = await session.execute(query)
                for row in result.mappings():
                    self.logger.debug(f"consume's query result: {row}")
                    await session.execute(
                        delete(SlackBot).where(c.id == row["id"])
                    )
                    await session.commit()
                    return True
            return False
        except Exception as e:
            message = (
                f"Failed to find any persistent data for state: {state} - {e}"
            )
            self.logger.warning(message)
            return False

    async def get_org_id(self, state: str) -> str | None:
        async with SessionLocal() as session:
            query = select(SlackBot).where(SlackBot.state == state)
            result = await session.execute(query)
            bot_state = result.scalars().first()
            if not bot_state:
                return None

            return bot_state.org_id


class SlackInstallationStore(AsyncInstallationStore):
    def __init__(
        self,
        client_id: str,
    ):
        self.client_id = client_id

    @property
    def logger(self) -> Logger:
        return reliably_logger

    async def async_save(  # type: ignore
        self, org_id: str, installation: Installation  # type: ignore
    ) -> None:
        async with SessionLocal() as session:
            i = installation.to_dict()
            i["client_id"] = self.client_id
            i["org_id"] = org_id

            i_column = SlackInstalls.c
            installations_rows = await session.execute(
                sqlalchemy.select(i_column.id)
                .where(SlackBot.org_id == org_id)
                .where(
                    and_(
                        i_column.client_id == self.client_id,
                        i_column.enterprise_id == installation.enterprise_id,
                        i_column.team_id == installation.team_id,
                        i_column.installed_at == i.get("installed_at"),
                    )
                )
                .limit(1)
            )
            installations_row_id: str | None = None
            for row in installations_rows.mappings():
                installations_row_id = row["id"]
            if installations_row_id is None:
                await session.execute(insert(SlackInstalls), i)
            else:
                update_statement = (
                    update(SlackInstalls)
                    .where(i_column.id == installations_row_id)
                    .values(**i)
                )
                await session.execute(update_statement, i)

            await session.commit()

        # bots
        await self.async_save_bot(installation.to_bot())

    async def async_save_bot(self, bot: Bot) -> None:
        async with SessionLocal() as session:
            # bots
            b = bot.to_dict()
            b["client_id"] = self.client_id

            b_column = SlackBot.c
            bots_rows = await session.execute(
                sqlalchemy.select(b_column.id)
                .where(
                    and_(
                        b_column.client_id == self.client_id,
                        b_column.enterprise_id == bot.enterprise_id,
                        b_column.team_id == bot.team_id,
                        b_column.installed_at == b.get("installed_at"),
                    )
                )
                .limit(1)
            )
            bots_row_id: str | None = None
            for row in bots_rows.mappings():
                bots_row_id = row["id"]
            if bots_row_id is None:
                await session.execute(insert(SlackBot), b)
            else:
                update_statement = (
                    update(SlackBot)
                    .where(b_column.id == bots_row_id)
                    .values(**b)
                )
                await session.execute(update_statement, b)

            await session.commit()

    async def async_find_bot(
        self,
        *,
        enterprise_id: str | None,
        team_id: str | None,
        is_enterprise_install: bool | None = False,
    ) -> Bot | None:
        if is_enterprise_install or team_id is None:
            team_id = None

        c = SlackBot.c
        query = (
            select(SlackBot)
            .where(
                and_(
                    c.client_id == self.client_id,
                    c.enterprise_id == enterprise_id,
                    c.team_id == team_id,
                )
            )
            .order_by(desc(c.installed_at))
            .limit(1)
        )

        async with SessionLocal() as session:
            result: object = await session.execute(query)
            for row in result.mappings():  # type: ignore
                return Bot(
                    app_id=row["app_id"],
                    enterprise_id=row["enterprise_id"],
                    enterprise_name=row["enterprise_name"],
                    team_id=row["team_id"],
                    team_name=row["team_name"],
                    bot_token=row["bot_token"],
                    bot_id=row["bot_id"],
                    bot_user_id=row["bot_user_id"],
                    bot_scopes=row["bot_scopes"],
                    bot_refresh_token=row["bot_refresh_token"],
                    bot_token_expires_at=row["bot_token_expires_at"],
                    is_enterprise_install=row["is_enterprise_install"],
                    installed_at=row["installed_at"],
                )
            return None

    async def async_find_installation(
        self,
        *,
        enterprise_id: str | None,
        team_id: str | None,
        user_id: str | None = None,
        is_enterprise_install: bool | None = False,
    ) -> Installation | None:
        if is_enterprise_install or team_id is None:
            team_id = None

        c = SlackInstalls.c
        where_clause = and_(
            c.client_id == self.client_id,
            c.enterprise_id == enterprise_id,
            c.team_id == team_id,
        )
        if user_id is not None:
            where_clause = and_(
                c.client_id == self.client_id,
                c.enterprise_id == enterprise_id,
                c.team_id == team_id,
                c.user_id == user_id,
            )

        query = (
            select(SlackInstalls)
            .where(where_clause)
            .order_by(desc(c.installed_at))
            .limit(1)
        )

        installation: Installation | None = None
        async with SessionLocal() as session:
            result: object = await session.execute(query)
            for row in result.mappings():  # type: ignore
                installation = Installation(
                    app_id=row["app_id"],
                    enterprise_id=row["enterprise_id"],
                    enterprise_name=row["enterprise_name"],
                    enterprise_url=row["enterprise_url"],
                    team_id=row["team_id"],
                    team_name=row["team_name"],
                    bot_token=row["bot_token"],
                    bot_id=row["bot_id"],
                    bot_user_id=row["bot_user_id"],
                    bot_scopes=row["bot_scopes"],
                    bot_refresh_token=row["bot_refresh_token"],
                    bot_token_expires_at=row["bot_token_expires_at"],
                    user_id=row["user_id"],
                    user_token=row["user_token"],
                    user_scopes=row["user_scopes"],
                    user_refresh_token=row["user_refresh_token"],
                    user_token_expires_at=row["user_token_expires_at"],
                    # Only the incoming webhook issued in the latest
                    # installation is set in this logic
                    incoming_webhook_url=row["incoming_webhook_url"],
                    incoming_webhook_channel=row["incoming_webhook_channel"],
                    incoming_webhook_channel_id=row[
                        "incoming_webhook_channel_id"
                    ],
                    incoming_webhook_configuration_url=row[
                        "incoming_webhook_configuration_url"
                    ],
                    is_enterprise_install=row["is_enterprise_install"],
                    token_type=row["token_type"],
                    installed_at=row["installed_at"],
                )

        if user_id is not None and installation is not None:
            # Retrieve the latest bot token, just in case
            # See also: https://github.com/slackapi/bolt-python/issues/664
            where_clause = and_(
                c.client_id == self.client_id,
                c.enterprise_id == enterprise_id,
                c.team_id == team_id,
                c.bot_token.is_not(None),  # the latest one that has a bot token
            )
            query = (
                select(SlackInstalls)
                .where(where_clause)
                .order_by(desc(c.installed_at))
                .limit(1)
            )
            async with SessionLocal() as session:
                obj: object = await session.execute(query)
                for row in obj.mappings():  # type: ignore
                    installation.bot_token = row["bot_token"]
                    installation.bot_id = row["bot_id"]
                    installation.bot_user_id = row["bot_user_id"]
                    installation.bot_scopes = row["bot_scopes"]
                    installation.bot_refresh_token = row["bot_refresh_token"]
                    installation.bot_token_expires_at = row[
                        "bot_token_expires_at"
                    ]

        return installation

    async def async_delete_bot(
        self,
        *,
        enterprise_id: str | None,
        team_id: str | None,
    ) -> None:
        c = SlackBot.c
        async with SessionLocal() as session:
            deletion = delete(SlackBot).where(
                and_(
                    c.client_id == self.client_id,
                    c.enterprise_id == enterprise_id,
                    c.team_id == team_id,
                )
            )
            await session.execute(deletion)
            await session.commit()

    async def async_delete_installation(
        self,
        *,
        enterprise_id: str | None,
        team_id: str | None,
        user_id: str | None = None,
    ) -> None:
        c = SlackInstalls.c
        async with SessionLocal() as session:
            if user_id is not None:
                deletion = delete(SlackInstalls).where(
                    and_(
                        c.client_id == self.client_id,
                        c.enterprise_id == enterprise_id,
                        c.team_id == team_id,
                        c.user_id == user_id,
                    )
                )
                await session.execute(deletion)
            else:
                deletion = delete(SlackInstalls).where(
                    and_(
                        c.client_id == self.client_id,
                        c.enterprise_id == enterprise_id,
                        c.team_id == team_id,
                    )
                )
                await session.execute(deletion)

            await session.commit()
