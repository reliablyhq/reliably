from sqlalchemy import Column, DateTime, Index, func, text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.database import Base

__all__ = ["Payment"]


class Payment(Base):
    __tablename__ = "payments"
    __mapper_args__ = {"eager_defaults": True}
    __table_args__ = (
        Index("ix_payments_payload", "payload", postgresql_using="gin"),
    )

    id = Column(
        UUID,
        primary_key=True,
        index=True,
        server_default=text("gen_random_uuid()"),
    )
    org_id = Column(UUID, nullable=False, index=True)
    created_date = Column(DateTime(timezone=True), server_default=func.now())
    payload = Column(JSONB, nullable=False)
