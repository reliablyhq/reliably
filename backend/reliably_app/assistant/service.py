import logging

from fastapi import APIRouter, Depends, status

from reliably_app import organization
from reliably_app.assistant import schemas, tasks
from reliably_app.dependencies.billing import must_be_within_billing_limits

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
    org: organization.models.Organization = Depends(
        organization.validators.valid_org
    ),
) -> schemas.Scenario | None:
    await must_be_within_billing_limits("assistant.scenario.new", org)

    return await tasks.scenario.generate_scenario(query.question, query.tags)
