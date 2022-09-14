from sqlalchemy import Column, DateTime, Index, String, func, text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.database import Base

__all__ = ["Plan"]


class Plan(Base):
    __tablename__ = "plans"
    __mapper_args__ = {"eager_defaults": True}
    __table_args__ = (
        Index("ix_plans_definition", "definition", postgresql_using="gin"),
    )

    id = Column(
        UUID,
        primary_key=True,
        index=True,
        server_default=text("gen_random_uuid()"),
    )
    created_date = Column(DateTime(timezone=True), server_default=func.now())
    org_id = Column(UUID, nullable=False, index=True)
    ref = Column(String, nullable=False, index=True, unique=True)
    status = Column(String, nullable=False, index=True)
    error = Column(String)
    definition = Column(JSONB, nullable=False)
