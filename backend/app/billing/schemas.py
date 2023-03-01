import sys
from datetime import datetime
from typing import Annotated, Any, Dict, List, Literal

from pydantic import UUID4, AnyUrl, conint, constr

from app.schemas import BaseSchema

__all__ = [
    "CheckoutSession",
    "BillingCheckoutSessionCreate",
    "BillingCheckoutSession",
    "BillingSubscriptionCheckout",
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


class BillingSubscriptionCheckout(BaseSchema):
    org_id: UUID4 | None
    upgrade: bool = False
    org_name: Annotated[
        str,
        constr(strip_whitespace=True, strict=True, min_length=3, max_length=64),
    ] | None


class BillingSubscription(BillingSubscriptionCreate):
    id: UUID4
    created_date: datetime


class BillingSubscriptions(BaseSchema):
    __root__: List[BillingSubscription]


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
    __root__: List[BillingInvoice]


class BillingFreePlanExperimentFeatureLimits(BaseSchema):
    custom: Annotated[int, conint(ge=0)] = 5
    total: Annotated[int, conint(ge=0)] = sys.maxsize


class BillingFreePlanExecutionFeatureLimits(BaseSchema):
    concurrent: Annotated[int, conint(ge=0)] = 1
    per_execution: Annotated[int, conint(ge=0)] = 10
    monthly_minutes: Annotated[int, conint(ge=0)] = 180


class BillingFreePlanLimits(BaseSchema):
    name: Literal["free"] = "free"
    members: Annotated[int, conint(ge=0)] = 1
    experiments: BillingFreePlanExperimentFeatureLimits = (
        BillingFreePlanExperimentFeatureLimits()
    )
    executions: BillingFreePlanExecutionFeatureLimits = (
        BillingFreePlanExecutionFeatureLimits()
    )
    retention: Annotated[int, conint(ge=0)] = 20160  # 2 weeks in minutes


class BillingStartUpPlanExperimentFeatureLimits(BaseSchema):
    custom: Annotated[int, conint(ge=0)] = sys.maxsize
    total: Annotated[int, conint(ge=0)] = sys.maxsize


class BillingStartUpPlanExecutionFeatureLimits(BaseSchema):
    concurrent: Annotated[int, conint(ge=0)] = 5
    per_execution: Annotated[int, conint(ge=0)] = 30
    monthly_minutes: Annotated[int, conint(ge=0)] = 300


class BillingStartUpPlanLimits(BaseSchema):
    name: Literal["startup"] = "startup"
    members: Annotated[int, conint(ge=0)] = 3
    experiments: BillingStartUpPlanExperimentFeatureLimits = (
        BillingStartUpPlanExperimentFeatureLimits()
    )
    executions: BillingStartUpPlanExecutionFeatureLimits = (
        BillingStartUpPlanExecutionFeatureLimits()
    )
    retention: Annotated[int, conint(ge=0)] = 120960  # 3 months in minutes


class BillingScaleUpPlanExperimentFeatureLimits(BaseSchema):
    custom: Annotated[int, conint(ge=0)] = sys.maxsize
    total: Annotated[int, conint(ge=0)] = sys.maxsize


class BillingScaleUpPlanExecutionFeatureLimits(BaseSchema):
    concurrent: Annotated[int, conint(ge=0)] = sys.maxsize
    per_execution: Annotated[int, conint(ge=0)] = 60
    monthly_minutes: Annotated[int, conint(ge=0)] = sys.maxsize


class BillingScaleUpPlanLimits(BaseSchema):
    name: Literal["scaleup"] = "scaleup"
    members: Annotated[int, conint(ge=0)] = 5
    experiments: BillingStartUpPlanLimits = BillingStartUpPlanLimits()
    executions: BillingScaleUpPlanExperimentFeatureLimits = (
        BillingScaleUpPlanExperimentFeatureLimits()
    )
    retention: Annotated[int, conint(ge=0)] = 525600  # 12 months in minutes


class BillingPlanDefinition(BaseSchema):
    name: Literal["free", "startup", "scaleup"]
    limits: (
        BillingFreePlanLimits
        | BillingStartUpPlanLimits
        | BillingScaleUpPlanLimits
    )


class BillingPlanCreate(BaseSchema):
    org_id: UUID4
    active: bool
    subscription_id: UUID4 | None
    definition: BillingPlanDefinition


class BillingPlan(BillingPlanCreate):
    id: UUID4
    created_date: datetime
    ended_date: datetime | None

    class Config:
        orm_mode = True
