from pydantic import AnyUrl

from app.schemas import BaseSchema

__all__ = [
    "CheckoutSession",
]

class CheckoutSession(BaseSchema):
    link: AnyUrl
    err: str
    