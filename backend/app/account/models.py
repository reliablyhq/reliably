from sqlalchemy import Column, DateTime, String, func, text
from sqlalchemy.dialects.postgresql import UUID

from app.database import Base

__all__ = ["User"]


class User(Base):
    __tablename__ = "users"
    __mapper_args__ = {"eager_defaults": True}

    id = Column(
        UUID,
        primary_key=True,
        index=True,
        server_default=text("gen_random_uuid()"),
    )
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    created_date = Column(DateTime, server_default=func.now())
