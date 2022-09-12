from typing import List, cast

from pydantic import UUID4
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete, select, func
import ujson

from . import models, schemas

__all__ = [
    "does_plan_belong_to_org",
    "create_plan",
    "get_plan",
    "get_plans",
    "delete_plan",
    "count_plans",
]


async def create_plan(
    db: AsyncSession,  org_id: UUID4, plan: schemas.PlanCreate
) -> models.Plan:
    # pydantic doesn't deal well with nested dicts containing UUID
    plan_dict = ujson.loads(plan.json())
    db_env = models.Plan(org_id=org_id, definition=plan_dict)
    db.add(db_env)
    await db.commit()

    return db_env


async def get_plan(
    db: AsyncSession, plan_id: UUID4
) -> models.Plan | None:
    return cast(
        models.Plan, await db.get(models.Plan, str(plan_id))
    )


async def get_plans(
    db: AsyncSession, org_id: UUID4, page: int = 0, limit: int = 10
) -> List[models.Plan]:
    results = await db.execute(
        select(models.Plan)
        .where(models.Plan.org_id == str(org_id))
        .offset(page)
        .limit(limit)
    )
    return results.scalars().all()


async def count_plans(
    db: AsyncSession, org_id: UUID4
) -> int:
    return (await db.execute(
        select(
            func.count(models.Plan.id)
        ).where(
            models.Plan.org_id == str(org_id)
        )
    )).scalar_one()


async def delete_plan(db: AsyncSession, plan_id: UUID4) -> None:
    await db.execute(
        delete(models.Plan).where(models.Plan.id == str(plan_id))
    )
    await db.commit()


async def does_plan_belong_to_org(
    db: AsyncSession,
    org_id: UUID4,
    plan_id: UUID4,
) -> bool:
    result = await db.execute(
        select(models.Plan)
        .where(models.Plan.id == str(plan_id))
        .where(models.Plan.org_id == str(org_id))
    )
    return result.scalar() is not None
