from datetime import datetime
from typing import Any, Dict, List

from authlib.oidc.core import UserInfo
from pydantic import UUID4

from reliably_app.schemas import BaseSchema

__all__ = ["User", "UserCreate", "UserIdentifier", "Users", "UserProfile"]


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
    as_agent: bool = False


class UserIdentifier(BaseSchema):  # pragma: no cover
    user_id: UUID4


class Users(BaseSchema):
    count: int
    items: List[User]


class UserProfile(UserBase):  # pragma: no cover
    id: UUID4
    openid_profile: Dict[str, Any]
