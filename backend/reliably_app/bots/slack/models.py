from sqlalchemy import Boolean, Column, DateTime, Index, String, func, text
from sqlalchemy.dialects.postgresql import UUID

from reliably_app.database import Base

__all__ = ["SlackBot", "SlackInstalls", "SlackOAuthState"]


class SlackBot(Base):
    __tablename__ = "slackbots"
    __mapper_args__ = {"eager_defaults": True}
    __table_args__ = (
        Index(
            "ix_slackbots_client_id",
            "client_id",
            "enterprise_id",
            "team_id",
            "installed_at",
        ),
    )

    id = Column(
        UUID,
        primary_key=True,
        index=True,
        server_default=text("gen_random_uuid()"),
    )
    org_id = Column(UUID, nullable=False, index=True)
    client_id = Column(String(32), nullable=False)
    app_id = Column(String(32), nullable=False)
    enterprise_id = Column(String(32), nullable=True)
    enterprise_name = Column(String(200), nullable=True)
    team_id = Column(String(32), nullable=True)
    team_name = Column(String(200), nullable=True)
    bot_token = Column(String(200), nullable=True)
    bot_id = Column(String(32), nullable=True)
    bot_user_id = Column(String(32), nullable=True)
    bot_scopes = Column(String(1000), nullable=True)
    bot_refresh_token = Column(String(200), nullable=True)
    bot_token_expires_at = Column(DateTime(timezone=True))
    is_enterprise_install = Column(Boolean, default=False, nullable=False)
    installed_at = Column(DateTime, nullable=False, server_default=func.now())


class SlackInstalls(Base):
    __tablename__ = "slackinstalls"
    __mapper_args__ = {"eager_defaults": True}
    __table_args__ = (
        Index(
            "ix_slackinstalls_client_id",
            "client_id",
            "enterprise_id",
            "team_id",
            "user_id",
            "installed_at",
        ),
    )

    id = Column(
        UUID,
        primary_key=True,
        index=True,
        server_default=text("gen_random_uuid()"),
    )
    org_id = Column(UUID, nullable=False, index=True)
    client_id = Column(String(32), nullable=False)
    app_id = Column(String(32), nullable=False)
    enterprise_id = Column(String(32), nullable=True)
    enterprise_name = Column(String(200), nullable=True)
    team_id = Column(String(32), nullable=True)
    team_name = Column(String(200), nullable=True)
    bot_token = Column(String(200), nullable=True)
    bot_id = Column(String(32), nullable=True)
    bot_user_id = Column(String(32), nullable=True)
    bot_scopes = Column(String(1000), nullable=True)
    bot_refresh_token = Column(String(200), nullable=True)
    bot_token_expires_at = Column(DateTime(timezone=True))
    user_id = Column(String(32), nullable=False)
    user_token = Column(String(200), nullable=True)
    user_scopes = Column(String(1000), nullable=True)
    user_refresh_token = Column(String(200), nullable=True)
    incoming_webhook_url = Column(String(200))
    incoming_webhook_channel = Column(String(200))
    incoming_webhook_channel_id = Column(String(200))
    incoming_webhook_configuration_url = Column(String(200))
    is_enterprise_install = Column(Boolean, default=False, nullable=False)
    installed_at = Column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class SlackOAuthState(Base):
    __tablename__ = "slackoauthstate"
    __mapper_args__ = {"eager_defaults": True}

    id = Column(
        UUID,
        primary_key=True,
        index=True,
        server_default=text("gen_random_uuid()"),
    )
    org_id = Column(UUID, nullable=False, index=True)
    state = Column(String(200), nullable=False)
    expire_at = Column(DateTime(timezone=True), nullable=False)
