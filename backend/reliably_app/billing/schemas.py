import sys
from datetime import datetime
from typing import Annotated, Any, Dict, Iterator, List, Literal

from pydantic import UUID4, AnyUrl, ConfigDict, PositiveInt, RootModel, constr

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
CEILING: int = int(1e9)
MAX = int(sys.maxsize)


class CheckoutSession(BaseSchema):
    link: AnyUrl
    err: str


class BillingCheckoutSessionCreate(BaseSchema):
    org_id: UUID4
    provider_id: str | None = None
    session: Dict[str, Any] | None = None


class BillingCheckoutSession(BaseSchema):
    id: UUID4
    created_date: datetime


class BillingSubscriptionCreate(BaseSchema):
    org_id: UUID4
    provider_id: str | None = None
    checkout_session_id: UUID4
    period_start: datetime | None = None
    period_end: datetime | None = None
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
    org_id: UUID4 | None = None
    upgrade: bool = False
    org_name: (
        Annotated[
            str,
            constr(  # type: ignore
                strip_whitespace=True, strict=True, min_length=3, max_length=64
            ),
        ]
        | None
    ) = None


class BillingSubscription(BillingSubscriptionCreate):
    model_config = ConfigDict(from_attributes=True)

    id: UUID4
    created_date: datetime


class BillingSubscriptions(RootModel):
    root: List[BillingSubscription]

    def __iter__(self) -> Iterator[BillingSubscription]:  # type: ignore
        return iter(self.root)

    def __getitem__(self, item: int) -> BillingSubscription:
        return self.root[item]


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


class BillingInvoices(RootModel):
    root: List[BillingInvoice]

    def __iter__(self) -> Iterator[BillingInvoice]:  # type: ignore
        return iter(self.root)

    def __getitem__(self, item: int) -> BillingInvoice:
        return self.root[item]


class BillingFreePlanExperimentFeatureLimits(BaseSchema):
    custom: PositiveInt = 5
    total: PositiveInt = MAX


class BillingFreePlanExecutionFeatureLimits(BaseSchema):
    concurrent: PositiveInt = 1
    per_execution: PositiveInt = 10
    monthly_minutes: PositiveInt = 180


class BillingFreePlanLimits(BaseSchema):
    name: Literal["free"] = "free"
    members: PositiveInt = 1
    experiments: BillingFreePlanExperimentFeatureLimits = (
        BillingFreePlanExperimentFeatureLimits()
    )
    executions: BillingFreePlanExecutionFeatureLimits = (
        BillingFreePlanExecutionFeatureLimits()
    )
    retention: PositiveInt = 20160


class BillingStartUpPlanExperimentFeatureLimits(BaseSchema):
    custom: PositiveInt = MAX
    total: PositiveInt = MAX


class BillingStartUpPlanExecutionFeatureLimits(BaseSchema):
    concurrent: PositiveInt = 5
    per_execution: PositiveInt = 30
    monthly_minutes: PositiveInt = 300


class BillingStartUpPlanLimits(BaseSchema):
    name: Literal["start"] = "start"
    members: PositiveInt = 3
    experiments: BillingStartUpPlanExperimentFeatureLimits = (
        BillingStartUpPlanExperimentFeatureLimits()
    )
    executions: BillingStartUpPlanExecutionFeatureLimits = (
        BillingStartUpPlanExecutionFeatureLimits()
    )
    retention: PositiveInt = 120960


class BillingScaleUpPlanExperimentFeatureLimits(BaseSchema):
    custom: PositiveInt = MAX
    total: PositiveInt = MAX


class BillingScaleUpPlanExecutionFeatureLimits(BaseSchema):
    concurrent: PositiveInt = MAX
    per_execution: PositiveInt = 60
    monthly_minutes: PositiveInt = MAX


class BillingScaleUpPlanLimits(BaseSchema):
    name: Literal["scale"] = "scale"
    members: PositiveInt = 5
    experiments: BillingScaleUpPlanExperimentFeatureLimits = (
        BillingScaleUpPlanExperimentFeatureLimits()
    )
    executions: BillingScaleUpPlanExecutionFeatureLimits = (
        BillingScaleUpPlanExecutionFeatureLimits()
    )
    retention: PositiveInt = 525600  # 12 months in minutes


class BillingOnPremisePlanExperimentFeatureLimits(BaseSchema):
    custom: PositiveInt = CEILING
    total: PositiveInt = CEILING


class BillingOnPremisePlanExecutionFeatureLimits(BaseSchema):
    concurrent: PositiveInt = CEILING
    per_execution: PositiveInt = CEILING
    monthly_minutes: PositiveInt = CEILING


class BillingOnPremisePlanLimits(BaseSchema):
    name: Literal["onpremise"] = "onpremise"
    members: PositiveInt = 300
    experiments: BillingOnPremisePlanExperimentFeatureLimits = (
        BillingOnPremisePlanExperimentFeatureLimits()
    )
    executions: BillingOnPremisePlanExecutionFeatureLimits = (
        BillingOnPremisePlanExecutionFeatureLimits()
    )
    retention: PositiveInt = 52560000  # 100 years in minutes


class BillingPlanDefinition(BaseSchema):
    name: Literal["free", "start", "scale", "onpremise"]
    limits: (
        BillingFreePlanLimits
        | BillingStartUpPlanLimits
        | BillingScaleUpPlanLimits
        | BillingOnPremisePlanLimits
    )


class BillingPlanCreate(BaseSchema):
    org_id: UUID4 | None = None
    active: bool
    subscription_id: UUID4 | None = None
    definition: BillingPlanDefinition


class BillingPlan(BaseSchema):
    model_config = ConfigDict(from_attributes=True)

    id: UUID4
    org_id: UUID4
    active: bool
    created_date: datetime
    ended_date: datetime | None = None
    subscription_id: UUID4 | None = None
    definition: BillingPlanDefinition


class BillinInfoSubscription(BaseSchema):
    id: UUID4 | None = None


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
    subscription: BillinInfoSubscription | None = None
    plan: BillinInfoPlan
