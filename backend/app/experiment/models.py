from sqlalchemy import Column, DateTime, Index, func, text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.database import Base

__all__ = ["Experiment"]


class Experiment(Base):
    __tablename__ = "experiments"
    __mapper_args__ = {"eager_defaults": True}
    __table_args__ = (
        Index(
            "ix_experiments_definition", "definition", postgresql_using="gin"
        ),
    )

    id = Column(
        UUID,
        primary_key=True,
        index=True,
        server_default=text("gen_random_uuid()"),
    )
    created_date = Column(DateTime(timezone=True), server_default=func.now())
    org_id = Column(UUID, nullable=False, index=True)
    definition = Column(JSONB, nullable=False)
