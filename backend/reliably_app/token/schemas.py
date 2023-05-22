from datetime import datetime
from typing import List

from pydantic import UUID4, SecretBytes

from reliably_app.schemas import BaseSchema

__all__ = ["Token", "TokenCreate", "TokenMeta", "Tokens"]


class Token(BaseSchema):
    id: UUID4
    name: str
    created_date: datetime
    token: SecretBytes

    class Config:
        orm_mode = True
        json_encoders = {
            SecretBytes: lambda v: v.get_secret_value().decode("utf-8")
            if v
            else None,
        }


class TokenMeta(BaseSchema):
    id: UUID4
    name: str
    created_date: datetime

    class Config:
        orm_mode = True


class TokenCreate(BaseSchema):
    name: str


class Tokens(BaseSchema):
    count: int
    items: List[Token]
