from typing import List

from reliably_app import account, organization, token
from reliably_app.schemas import BaseSchema

__all__ = ["Info", "Tokens"]


class Info(BaseSchema):
    profile: account.schemas.UserProfile
    orgs: List[organization.schemas.Organization]

    class Config:
        orm_mode = True


class Tokens(BaseSchema):
    org: organization.schemas.Organization
    tokens: List[token.schemas.TokenMeta]

    class Config:
        orm_mode = True
