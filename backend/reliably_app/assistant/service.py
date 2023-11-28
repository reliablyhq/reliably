import logging

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from reliably_app import account, organization
from reliably_app.assistant import crud, models, schemas, tasks
from reliably_app.dependencies.auth import with_user_in_org
from reliably_app.dependencies.billing import must_be_within_billing_limits
from reliably_app.dependencies.database import get_db

__all__ = ["router"]

logger = logging.getLogger("reliably_app")
router = APIRouter(prefix="/assistant")


@router.post(
    "/scenario/new",
    response_model=schemas.Scenario,
    status_code=status.HTTP_200_OK,
    description="Generate a new scenario",
    tags=["Assistant"],
    summary="Generate a new scenario",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.Scenario,
            "description": "OK",
        },
        status.HTTP_429_TOO_MANY_REQUESTS: {
            "model": str,
            "description": "Not allowed in your plan",
        },
    },
)
async def scenario_new(
    query: schemas.ScenarioQuery,
    user: account.models.User = Depends(with_user_in_org),
    org: organization.models.Organization = Depends(
        organization.validators.valid_org
    ),
    db: AsyncSession = Depends(get_db),
) -> models.AssistantScenario | None:
    await must_be_within_billing_limits("assistant.scenario.new", org)

    scenario = await tasks.scenario.generate_scenario(
        query.question, query.tags
    )

    return await crud.store_scenario(
        db, org.id, user.id, query, scenario  # type: ignore
    )
