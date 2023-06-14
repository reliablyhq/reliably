from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import Column, DateTime, Index, func, text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column

from reliably_proxy.database import Base

__all__ = ["Customer"]


class Customer(Base):
    __tablename__ = "customers"
    __mapper_args__ = {"eager_defaults": True}
    __table_args__ = (
        Index("ix_customers_definition", "definition", postgresql_using="gin"),
    )

    id: Mapped[UUID] = mapped_column(
        PgUUID,
        primary_key=True,
        index=True,
        server_default=text("gen_random_uuid()"),
    )
    created_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    name: Mapped[str] = mapped_column(nullable=False, index=True, unique=True)
    token: Mapped[str] = mapped_column(nullable=False, index=True, unique=True)
    scope: Mapped[str] = mapped_column(nullable=True, index=True, unique=True)
    definition: Mapped[dict[str, Any]] = Column(
        JSONB, nullable=False  # type: ignore
    )
