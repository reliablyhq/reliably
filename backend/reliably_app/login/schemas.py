from datetime import datetime
from typing import Dict

from pydantic import UUID4

from reliably_app.schemas import BaseSchema

__all__ = [
    "AuthFlow",
]


class AuthFlow(BaseSchema):
    id: UUID4
    created_date: datetime
    provider: str
    state: Dict[str, str]

    class Config:
        orm_mode = True
