from typing import Literal

from fastapi import Depends, HTTPException, status
from pydantic import UUID4
from sqlalchemy.ext.asyncio import AsyncSession

from app import organization
from app.dependencies.database import get_db

from . import crud, models, schemas

__all__ = ["valid_subscription", "must_be_within_billing_limits"]


async def valid_subscription(
    subscription_id: UUID4,
    org: organization.models.Organization = Depends(
        organization.validators.valid_org
    ),
    db: AsyncSession = Depends(get_db),
) -> models.BillingSubscription:
    if not await crud.does_subscription_belong_to_org(
        db, org.id, subscription_id  # type: ignore
    ):
        raise HTTPException(status.HTTP_404_NOT_FOUND)

    sub = await crud.get_subscription(
        db, org.id, subscription_id  # type: ignore
    )
    if not sub:  # pragma: no cover
        raise HTTPException(status.HTTP_404_NOT_FOUND)

    return sub


async def must_be_within_billing_limits(
    resource: Literal["experiment.custom.new", "executions.concurrent"],
    org: organization.models.Organization = Depends(
        organization.validators.valid_org
    ),
    db: AsyncSession = Depends(get_db),
) -> None:
    plan = await crud.get_active_plan(db, org.id)  # type: ignore
    if not plan:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    billing_plan = schemas.BillingPlan.from_orm(plan)
    limits = billing_plan.definition.limits

    match resource:
        case "experiment.custom.new":
            c = org.experiments_count
            if c >= limits.experiments.custom:  # type: ignore
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail={
                        "code": 429,
                        "message": "Limit of custom experiments reached.",
                        "error": {
                            "limits_reached": True,
                            "resource": "experiment",
                            "hint": "Delete an existing custom experiment",
                        },
                    },
                )
        case "executions.concurrent":
            c = org.running_executions_count
            if c >= limits.executions.concurrent:  # type: ignore
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail={
                        "code": 429,
                        "message": "Limit of concurrent executions reached.",
                        "error": {
                            "limits_reached": True,
                            "resource": "execution",
                            "hint": "Retry after one of the running executions",
                        },
                    },
                )
