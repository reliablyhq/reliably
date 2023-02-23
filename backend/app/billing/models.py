from sqlalchemy import (
    Column,
    DateTime,
    Identity,
    Index,
    Integer,
    String,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.database import Base

__all__ = ["BillingPlan", "Payment"]


class Payment(Base):
    __tablename__ = "payments"
    __mapper_args__ = {"eager_defaults": True}
    __table_args__ = (
        Index("ix_payments_session", "session", postgresql_using="gin"),
    )

    id = Column(
        UUID,
        primary_key=True,
        index=True,
        server_default=text("gen_random_uuid()"),
    )
    org_id = Column(UUID, nullable=False, index=True)
    created_date = Column(DateTime(timezone=True), server_default=func.now())
    reference = Column(
        Integer, Identity(start=100, cycle=True), index=True, unique=True
    )
    session_id = Column(String, nullable=True, index=True, unique=True)
    session = Column(JSONB, nullable=True)


class BillingPlan(Base):
    __tablename__ = "billing_plans"
    __mapper_args__ = {"eager_defaults": True}
    __table_args__ = (
        Index(
            "ix_billing_plans_definition", "definition", postgresql_using="gin"
        ),
    )

    id = Column(
        UUID,
        primary_key=True,
        index=True,
        server_default=text("gen_random_uuid()"),
    )
    org_id = Column(UUID, nullable=False, index=True)
    created_date = Column(DateTime(timezone=True), server_default=func.now())
    definition = Column(JSONB, nullable=True)
