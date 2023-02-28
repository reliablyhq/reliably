from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Identity,
    Integer,
    String,
    UniqueConstraint,
    func,
    text,
)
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
    created_date = Column(DateTime(timezone=True), server_default=func.now())
    experiments_count = Column(
        Integer, nullable=False, default=0, server_default=text("0")
    )
    executions_count = Column(
        Integer, nullable=False, default=0, server_default=text("0")
    )
    running_executions_count = Column(
        Integer, nullable=False, default=0, server_default=text("0")
    )
    plans_count = Column(
        Integer, nullable=False, default=0, server_default=text("0")
    )
    users_count = Column(
        Integer, nullable=False, default=1, server_default=text("1")
    )
    service_account = Column(String, nullable=True)
    role = Column(String, nullable=True)


# we don't want strict foreignkey many-to-many relationships here.
# we just want to record the association in a loose way
class OrganizationUsers(Base):
    __tablename__ = "organization_users"
    __table_args__ = (UniqueConstraint("org_id", "user_id"),)

    id = Column(Integer, Identity(cycle=True), primary_key=True)
    org_id = Column("org_id", UUID, nullable=False, index=True)
    user_id = Column("user_id", UUID, nullable=False, index=True)
    owner = Column(Boolean, nullable=False, default=False)
