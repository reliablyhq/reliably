from sqlalchemy import Column, DateTime, Identity, Integer, String, func, text
from sqlalchemy.dialects.postgresql import UUID

from app.database import Base

__all__ = ["Organization", "OrganizationUsers"]


class Organization(Base):
    __tablename__ = "organization"
    __mapper_args__ = {"eager_defaults": True}

    id = Column(
        UUID,
        primary_key=True,
        index=True,
        server_default=text("gen_random_uuid()"),
    )
    name = Column(String, nullable=False, index=True, unique=True)
    created_date = Column(DateTime, server_default=func.now())


# we don't want strict foreignkey many-to-many relationships here.
# we just want to record the association in a loose way
class OrganizationUsers(Base):
    __tablename__ = "organization_users"

    id = Column(Integer, Identity(cycle=True), primary_key=True)
    org_id = Column("org_id", UUID, nullable=False, index=True)
    user_id = Column("user_id", UUID, nullable=False, index=True)
