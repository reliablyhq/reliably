from datetime import datetime
from typing import Any, Dict, List, Literal

from pydantic import UUID4, AnyUrl

from app.schemas import BaseSchema

__all__ = [
    "CheckoutSession",
    "BillingCheckoutSessionCreate",
    "BillingCheckoutSession",
    "BillingSubscriptionCreate",
    "BillingSubscription",
    "BillingInvoiceCreate",
    "BillingInvoice",
]


class CheckoutSession(BaseSchema):
    link: AnyUrl
    err: str


class BillingCheckoutSessionCreate(BaseSchema):
    org_id: UUID4
    provider_id: str | None
    session: Dict[str, Any] | None


class BillingCheckoutSession(BaseSchema):
    id: UUID4
    created_date: datetime


class BillingSubscriptionCreate(BaseSchema):
    org_id: UUID4
    provider_id: str | None
    checkout_session_id: UUID4
    period_start: datetime | None
    period_end: datetime | None
    status: Literal[
        "incomplete",
        "incomplete_expired",
        "trialing",
        "active",
        "past_due",
        "canceled",
        "unpaid",
    ] = "incomplete"


class BillingSubscription(BillingSubscriptionCreate):
    id: UUID4
    created_date: datetime


class BillingSubscriptions(BaseSchema):
    __root__ = List[BillingSubscription]


class BillingInvoiceCreate(BaseSchema):
    provider_id: str
    subscription_id: UUID4
    status: Literal[
        "draft",
        "open",
        "paid",
        "uncollectible",
        "void",
    ]


class BillingInvoice(BillingInvoiceCreate):
    id: UUID4
    created_date: datetime


class BillingInvoices(BaseSchema):
    __root__ = List[BillingInvoice]
