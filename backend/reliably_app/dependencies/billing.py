from typing import Literal

from fastapi import HTTPException, status

from reliably_app import billing, organization
from reliably_app.database import SessionLocal

__all__ = ["must_be_within_billing_limits"]


async def must_be_within_billing_limits(
    resource: Literal[
        "experiment.custom.new",
        "executions.concurrent",
        "experiment.remaining_time",
        "organization.members.add",
        "organization.invite.new",
        "organization.invite.get",
        "assistant.scenario.new",
    ],
    org: organization.models.Organization,
) -> None:
    async with SessionLocal() as db:
        plan = await billing.crud.get_active_plan(db, org.id)  # type: ignore
        if not plan:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail={
                    "code": 429,
                    "message": "Organization not linked to a plan.",
                },
            )

        billing_plan = billing.schemas.BillingPlan.model_validate(
            plan, from_attributes=True
        )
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
            case "experiment.remaining_time":
                c = org.consumed_minutes
                if c >= limits.executions.monthly_minutes:  # type: ignore
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        detail={
                            "code": 429,
                            "message": "No remaining execution time left.",
                            "error": {
                                "limits_reached": True,
                                "resource": "execution",
                                "hint": "Upgrade your plan or wait next month",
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
                            "message": "Limit of concurrent executions.",
                            "error": {
                                "limits_reached": True,
                                "resource": "execution",
                                "hint": "Retry later",
                            },
                        },
                    )
            case "organization.members.add":
                c = org.users_count
                if c >= limits.members:  # type: ignore
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        detail={
                            "code": 429,
                            "message": "Limit of organization members.",
                            "error": {
                                "limits_reached": True,
                                "resource": "organization",
                                "hint": "Upgrade your plan",
                            },
                        },
                    )
            case "organization.invite.get":
                if billing_plan.definition.name == "free":
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        detail={
                            "code": 429,
                            "message": "Cannot get a link in free plan.",
                            "error": {
                                "limits_reached": True,
                                "resource": "invitation",
                                "hint": "Upgrade your plan",
                            },
                        },
                    )
            case "organization.invite.new":
                if billing_plan.definition.name == "free":
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        detail={
                            "code": 429,
                            "message": "Cannot generate a link in free plan.",
                            "error": {
                                "limits_reached": True,
                                "resource": "invitation",
                                "hint": "Upgrade your plan",
                            },
                        },
                    )
            case "assistant.scenario.new":
                if billing_plan.definition.name == "free":
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        detail={
                            "code": 429,
                            "message": "Assistant cannot generate a scenario in free plan.",  # noqa E501
                            "error": {
                                "limits_reached": True,
                                "resource": "assistant",
                                "hint": "Upgrade your plan",
                            },
                        },
                    )
