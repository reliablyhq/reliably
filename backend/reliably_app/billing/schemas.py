import sys
from datetime import datetime
from typing import Any, Dict, List, Literal

from pydantic import UUID4, AnyUrl, conint, constr

from reliably_app.schemas import BaseSchema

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
CEILING = 1e9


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
    plan_name: Literal["start", "scale"]
    org_id: UUID4 | None
    upgrade: bool = False
    org_name: constr(  # type: ignore
        strip_whitespace=True, strict=True, min_length=3, max_length=64
    ) | None


class BillingSubscription(BillingSubscriptionCreate):
    id: UUID4
    created_date: datetime

    class Config:
        orm_mode = True


class BillingSubscriptions(BaseSchema):
    __root__: List[BillingSubscription]


class BillingInvoiceCreate(BaseSchema):
    org_id: UUID4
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
    custom: conint(ge=0) = 5  # type: ignore
    total: conint(ge=0) = sys.maxsize  # type: ignore


class BillingFreePlanExecutionFeatureLimits(BaseSchema):
    concurrent: conint(ge=0) = 1  # type: ignore
    per_execution: conint(ge=0) = 10  # type: ignore
    monthly_minutes: conint(ge=0) = 180  # type: ignore


class BillingFreePlanLimits(BaseSchema):
    name: Literal["free"] = "free"
    members: conint(ge=0) = 1  # type: ignore
    experiments: BillingFreePlanExperimentFeatureLimits = (
        BillingFreePlanExperimentFeatureLimits()
    )
    executions: BillingFreePlanExecutionFeatureLimits = (
        BillingFreePlanExecutionFeatureLimits()
    )
    retention: conint(ge=0) = 20160  # type: ignore


class BillingStartUpPlanExperimentFeatureLimits(BaseSchema):
    custom: conint(ge=0) = sys.maxsize  # type: ignore
    total: conint(ge=0) = sys.maxsize  # type: ignore


class BillingStartUpPlanExecutionFeatureLimits(BaseSchema):
    concurrent: conint(ge=0) = 5  # type: ignore
    per_execution: conint(ge=0) = 30  # type: ignore
    monthly_minutes: conint(ge=0) = 300  # type: ignore


class BillingStartUpPlanLimits(BaseSchema):
    name: Literal["start"] = "start"
    members: conint(ge=0) = 3  # type: ignore
    experiments: BillingStartUpPlanExperimentFeatureLimits = (
        BillingStartUpPlanExperimentFeatureLimits()
    )
    executions: BillingStartUpPlanExecutionFeatureLimits = (
        BillingStartUpPlanExecutionFeatureLimits()
    )
    retention: conint(ge=0) = 120960  # type: ignore


class BillingScaleUpPlanExperimentFeatureLimits(BaseSchema):
    custom: conint(ge=0) = sys.maxsize  # type: ignore
    total: conint(ge=0) = sys.maxsize  # type: ignore


class BillingScaleUpPlanExecutionFeatureLimits(BaseSchema):
    concurrent: conint(ge=0) = sys.maxsize  # type: ignore
    per_execution: conint(ge=0) = 60  # type: ignore
    monthly_minutes: conint(ge=0) = sys.maxsize  # type: ignore


class BillingScaleUpPlanLimits(BaseSchema):
    name: Literal["scale"] = "scale"
    members: conint(ge=0) = 5  # type: ignore
    experiments: BillingScaleUpPlanExperimentFeatureLimits = (
        BillingScaleUpPlanExperimentFeatureLimits()
    )
    executions: BillingScaleUpPlanExecutionFeatureLimits = (
        BillingScaleUpPlanExecutionFeatureLimits()
    )
    retention: conint(ge=0) = 525600  # type: ignore  # 12 months in minutes


class BillingOnPremisePlanExperimentFeatureLimits(BaseSchema):
    custom: conint(ge=0) = CEILING  # type: ignore
    total: conint(ge=0) = CEILING  # type: ignore


class BillingOnPremisePlanExecutionFeatureLimits(BaseSchema):
    concurrent: conint(ge=0) = CEILING  # type: ignore
    per_execution: conint(ge=0) = CEILING  # type: ignore
    monthly_minutes: conint(ge=0) = CEILING  # type: ignore


class BillingOnPremisePlanLimits(BaseSchema):
    name: Literal["onpremise"] = "onpremise"
    members: conint(ge=0) = 300  # type: ignore
    experiments: BillingOnPremisePlanExperimentFeatureLimits = (
        BillingOnPremisePlanExperimentFeatureLimits()
    )
    executions: BillingOnPremisePlanExecutionFeatureLimits = (
        BillingOnPremisePlanExecutionFeatureLimits()
    )
    retention: conint(ge=0) = 52560000  # type: ignore  # 100 years in minutes


class BillingPlanDefinition(BaseSchema):
    name: Literal["free", "start", "scale", "onpremise"]
    limits: (
        BillingFreePlanLimits
        | BillingStartUpPlanLimits
        | BillingScaleUpPlanLimits
        | BillingOnPremisePlanLimits
    )


class BillingPlanCreate(BaseSchema):
    org_id: UUID4 | None
    active: bool
    subscription_id: UUID4 | None
    definition: BillingPlanDefinition


class BillingPlan(BaseSchema):
    id: UUID4
    org_id: UUID4
    active: bool
    created_date: datetime
    ended_date: datetime | None
    subscription_id: UUID4 | None
    definition: BillingPlanDefinition

    class Config:
        orm_mode = True


class BillinInfoSubscription(BaseSchema):
    id: UUID4 | None


class BillinInfoPlanRemaining(BaseSchema):
    executions: int
    experiments: int
    minutes: int
    members: int


class BillinInfoPlan(BaseSchema):
    name: Literal["free", "start", "scale", "onpremise"]
    remaining: BillinInfoPlanRemaining


class BillinInfo(BaseSchema):
    org_id: UUID4
    subscription: BillinInfoSubscription | None
    plan: BillinInfoPlan
