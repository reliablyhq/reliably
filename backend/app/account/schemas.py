from pydantic import UUID4

from app.schemas import BaseSchema

__all__ = ["User", "UserCreate", "UserIdentifier"]


class UserBase(BaseSchema):  # pragma: no cover
    username: str
    email: str | None


class User(UserBase):
    id: UUID4

    class Config:
        orm_mode = True


class UserCreate(UserBase):
    pass


class UserIdentifier(BaseSchema):  # pragma: no cover
    user_id: UUID4
