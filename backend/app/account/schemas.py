from datetime import datetime
from typing import List

from authlib.oidc.core import UserInfo
from pydantic import UUID4

from app.schemas import BaseSchema

__all__ = ["User", "UserCreate", "UserIdentifier"]


class UserBase(BaseSchema):  # pragma: no cover
    username: str
    email: str | None


class User(UserBase):
    id: UUID4
    created_date: datetime

    class Config:
        orm_mode = True


class UserCreate(UserBase):
    openid: UserInfo | None


class UserIdentifier(BaseSchema):  # pragma: no cover
    user_id: UUID4


class Users(BaseSchema):
    count: int
    items: List[User]
