from datetime import datetime
from typing import Annotated, List

from pydantic import UUID4, HttpUrl, constr

from app import account
from app.schemas import BaseSchema

__all__ = [
    "Organization",
    "OrganizationCreate",
    "OrganizationInvite",
    "OrganizationUsers",
    "Organizations",
    "OrganizationNameCandidate",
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


class OrganizationInvite(BaseSchema):
    link: HttpUrl


class OrganizationNameCandidate(BaseSchema):
    name: Annotated[
        str,
        constr(strip_whitespace=True, strict=True, min_length=3, max_length=64),
    ]


class OrganizationNameAvailable(BaseSchema):
    available: bool = False
