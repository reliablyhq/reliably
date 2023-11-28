from typing import cast

from pydantic import UUID4
from sqlalchemy.ext.asyncio import AsyncSession

from reliably_app.assistant import models, schemas

__all__ = [
    "get_scenario",
    "store_scenario",
    "store_scenario_experiment",
]


async def store_scenario(
    db: AsyncSession,
    org_id: UUID4,
    user_id: UUID4,
    query: schemas.ScenarioQuery,
    suggestion: schemas.ScenarioSuggestion,
) -> models.AssistantScenario:
    scenario = models.AssistantScenario(
        org_id=org_id,
        user_id=user_id,
        query=query.model_dump(),
        suggestion=suggestion.model_dump(),
    )
    db.add(scenario)
    await db.commit()

    return scenario


async def store_scenario_experiment(
    db: AsyncSession,
    scenario: models.AssistantScenario,
    experiment_id: UUID4,
) -> None:
    scenario.experiment_id = experiment_id  # type: ignore
    await db.commit()


async def get_scenario(
    db: AsyncSession, scenario_id: UUID4
) -> models.AssistantScenario | None:
    return cast(
        models.AssistantScenario,
        await db.get(models.AssistantScenario, str(scenario_id)),
    )
