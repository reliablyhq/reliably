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

__all__ = ["BillingPlan", "Payment", "BillingInvoice"]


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
    session_id = Column(String, nullable=True)
    created_date = Column(DateTime(timezone=True), server_default=func.now())
    reference = Column(
        Integer, Identity(always=False, start=100, cycle=True), nullable=False
    )
    session = Column(JSONB, nullable=True)


class BillingInvoice(Base):
    __tablename__ = "billing_invoices"
    __mapper_args__ = {"eager_defaults": True}

    id = Column(
        UUID,
        primary_key=True,
        index=True,
        server_default=text("gen_random_uuid()"),
    )
    created_date = Column(DateTime(timezone=True), server_default=func.now())
    subscription_id = Column(UUID, nullable=False, index=True)
    provider_id = Column(String, unique=True, index=True)
    status = Column(String)


class BillingSubscription(Base):
    __tablename__ = "billing_subscriptions"
    __mapper_args__ = {"eager_defaults": True}

    id = Column(
        UUID,
        primary_key=True,
        index=True,
        server_default=text("gen_random_uuid()"),
    )
    org_id = Column(UUID, nullable=False, index=True)
    created_date = Column(DateTime(timezone=True), server_default=func.now())
    checkout_session_id = Column(UUID, nullable=False)
    provider_id = Column(String, index=True, unique=True)
    status = Column(String, nullable=False)
    period_start = Column(DateTime, nullable=True)
    period_end = Column(DateTime, nullable=True)


class BillingCheckoutSession(Base):
    __tablename__ = "billing_checkout_sessions"
    __mapper_args__ = {"eager_defaults": True}

    id = Column(
        UUID,
        primary_key=True,
        index=True,
        server_default=text("gen_random_uuid()"),
    )
    org_id = Column(UUID, nullable=False, index=True)
    created_date = Column(DateTime(timezone=True), server_default=func.now())
    provider_id = Column(String, index=True, unique=True, nullable=True)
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
