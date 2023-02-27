from typing import Literal

from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import billing, organization
from app.dependencies.database import get_db
from app.dependencies.org import valid_org

__all__ = ["must_be_within_billing_limits"]


async def must_be_within_billing_limits(
    resource: Literal["experiment.custom.new", "executions.concurrent"],
    org: organization.models.Organization = Depends(valid_org),
    db: AsyncSession = Depends(get_db),
) -> None:
    plan = await billing.crud.get_active_plan(db, org.id)  # type: ignore
    if not plan:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    billing_plan = billing.schemas.BillingPlan.from_orm(plan)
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
