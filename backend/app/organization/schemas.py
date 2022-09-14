from datetime import datetime
from typing import List

from pydantic import UUID4

from app import account
from app.schemas import BaseSchema

__all__ = [
    "Organization",
    "OrganizationCreate",
    "OrganizationUsers",
    "Organizations",
]


class Organization(BaseSchema):
    id: UUID4
    name: str
    created_date: datetime

    class Config:
        orm_mode = True


class OrganizationUsers(BaseSchema):
    org: Organization
    users: List[account.schemas.User]

    class Config:
        orm_mode = True


class OrganizationCreate(BaseSchema):
    name: str


class OrganizationUserInvite(BaseSchema):
    user_id: UUID4


class Organizations(BaseSchema):
    count: int
    items: List[Organization]
