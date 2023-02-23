from datetime import datetime
from typing import Any, Dict

from pydantic import UUID4, AnyUrl

from app.schemas import BaseSchema

__all__ = ["CheckoutSession", "Payment", "PaymentCreate"]


class CheckoutSession(BaseSchema):
    link: AnyUrl
    err: str


class PaymentCreate(BaseSchema):
    org_id: UUID4
    session: Dict[str, Any] | None


class Payment(BaseSchema):
    id: UUID4
    org_id: UUID4
    created_date: datetime
    session: Dict[str, Any] | None
