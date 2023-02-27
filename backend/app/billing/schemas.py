import sys
from datetime import datetime
from typing import Annotated, Any, Dict, List, Literal

from pydantic import UUID4, AnyUrl, conint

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
    custom: Literal[5] = 5
    total: Annotated[int, conint(ge=0)] = sys.maxsize


class BillingFreePlanExecutionFeatureLimits(BaseSchema):
    concurrent: Literal[1] = 1
    per_execution: Literal[10] = 10
    monthly_minutes: Literal[180] = 180


class BillingFreePlanLimits(BaseSchema):
    name: Literal["free"] = "free"
    members: Literal[1] = 1
    experiments: BillingFreePlanExperimentFeatureLimits = (
        BillingFreePlanExperimentFeatureLimits()
    )
    executions: BillingFreePlanExecutionFeatureLimits = (
        BillingFreePlanExecutionFeatureLimits()
    )
    retention: Literal[20160] = 20160  # 2 weeks in minutes


class BillingStartUpPlanExperimentFeatureLimits(BaseSchema):
    custom: Annotated[int, conint(ge=0)] = sys.maxsize
    total: Annotated[int, conint(ge=0)] = sys.maxsize


class BillingStartUpPlanExecutionFeatureLimits(BaseSchema):
    concurrent: Literal[5] = 5
    per_execution: Literal[30] = 30
    monthly_minutes: Literal[300] = 300


class BillingStartUpPlanLimits(BaseSchema):
    name: Literal["startup"] = "startup"
    members: Literal[3] = 3
    experiments: BillingStartUpPlanExperimentFeatureLimits = (
        BillingStartUpPlanExperimentFeatureLimits()
    )
    executions: BillingStartUpPlanExecutionFeatureLimits = (
        BillingStartUpPlanExecutionFeatureLimits()
    )
    retention: Literal[120960] = 120960  # 3 months in minutes


class BillingScaleUpPlanExperimentFeatureLimits(BaseSchema):
    custom: Annotated[int, conint(ge=0)] = sys.maxsize
    total: Annotated[int, conint(ge=0)] = sys.maxsize


class BillingScaleUpPlanExecutionFeatureLimits(BaseSchema):
    concurrent: Annotated[int, conint(ge=0)] = sys.maxsize
    per_execution: Literal[60] = 60
    monthly_minutes: Annotated[int, conint(ge=0)]


class BillingScaleUpPlanLimits(BaseSchema):
    name: Literal["scaleup"] = "scaleup"
    members: Literal[5] = 5
    experiments: BillingStartUpPlanLimits = BillingStartUpPlanLimits()
    executions: BillingScaleUpPlanExperimentFeatureLimits = (
        BillingScaleUpPlanExperimentFeatureLimits()
    )
    retention: Literal[525600] = 525600  # 12 months in minutes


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
    subscription_id = UUID4 | None
    definition: BillingPlanDefinition


class BillingPlan(BillingPlanCreate):
    id: UUID4
    created_date: datetime
    ended_date: datetime | None

    class Config:
        orm_mode = True
