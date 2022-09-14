from typing import List, cast

from pydantic import UUID4
from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from . import models, schemas

__all__ = [
    "does_experiment_belong_to_org",
    "create_experiment",
    "get_experiment",
    "get_experiments",
    "delete_experiment",
    "count_experiments",
]


async def create_experiment(
    db: AsyncSession, org_id: UUID4, exp: schemas.ExperimentCreate
) -> models.Experiment:
    db_exp = models.Experiment(org_id=org_id, definition=exp.definition)
    db.add(db_exp)
    await db.commit()

    return db_exp


async def count_experiments(db: AsyncSession, org_id: UUID4) -> int:
    return (
        await db.execute(
            select(func.count(models.Experiment.id)).where(
                models.Experiment.org_id == str(org_id)
            )
        )
    ).scalar_one()


async def get_experiment(
    db: AsyncSession, exp_id: UUID4
) -> models.Experiment | None:
    return cast(models.Experiment, await db.get(models.Experiment, str(exp_id)))


async def get_experiments(
    db: AsyncSession, org_id: UUID4, page: int = 0, limit: int = 10
) -> List[models.Experiment]:
    results = await db.execute(
        select(models.Experiment)
        .where(models.Experiment.org_id == str(org_id))
        .offset(page)
        .limit(limit)
    )
    return results.scalars().all()


async def delete_experiment(db: AsyncSession, exp_id: UUID4) -> None:
    await db.execute(
        delete(models.Experiment).where(models.Experiment.id == str(exp_id))
    )
    await db.commit()


async def does_experiment_belong_to_org(
    db: AsyncSession,
    org_id: UUID4,
    exp_id: UUID4,
) -> bool:
    result = await db.execute(
        select(models.Experiment)
        .where(models.Experiment.id == str(exp_id))
        .where(models.Experiment.org_id == str(org_id))
    )
    return result.scalar() is not None
