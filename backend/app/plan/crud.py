import secrets
from typing import List, cast

import ujson
from pydantic import UUID4
from sqlalchemy import delete, desc, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from . import models, schemas

__all__ = [
    "does_plan_belong_to_org",
    "create_plan",
    "get_plan",
    "get_plan_by_ref",
    "get_plans",
    "delete_plan",
    "count_plans",
]


async def create_plan(
    db: AsyncSession, org_id: UUID4, plan: schemas.PlanCreate
) -> models.Plan:
    # pydantic doesn't deal well with nested dicts containing UUID
    plan_dict = ujson.loads(plan.json())
    db_env = models.Plan(
        org_id=org_id,
        definition=plan_dict,
        ref=secrets.token_hex(16),
        status=schemas.PlanStatus.creating,
    )
    db.add(db_env)
    await db.commit()

    return db_env


async def get_plan(db: AsyncSession, plan_id: UUID4) -> models.Plan | None:
    return cast(models.Plan, await db.get(models.Plan, str(plan_id)))


async def get_plan_by_ref(
    db: AsyncSession, org_id: UUID4, ref: str
) -> models.Plan | None:
    result = await db.execute(
        select(models.Plan)
        .where(models.Plan.org_id == str(org_id))
        .where(models.Plan.ref == str(ref))
        .order_by(desc(models.Plan.created_date))
    )
    return result.scalar()


async def get_plans(
    db: AsyncSession, org_id: UUID4, page: int = 0, limit: int = 10
) -> List[models.Plan]:
    results = await db.execute(
        select(models.Plan)
        .where(models.Plan.org_id == str(org_id))
        .order_by(desc(models.Plan.created_date))
        .offset(page)
        .limit(limit)
    )
    return results.scalars().all()


async def count_plans(db: AsyncSession, org_id: UUID4) -> int:
    return (
        await db.execute(
            select(func.count(models.Plan.id)).where(
                models.Plan.org_id == str(org_id)
            )
        )
    ).scalar_one()


async def delete_plan(db: AsyncSession, plan_id: UUID4) -> None:
    await db.execute(delete(models.Plan).where(models.Plan.id == str(plan_id)))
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


async def set_status(
    db: AsyncSession,
    plan_id: UUID4,
    status: schemas.PlanStatus,
    error: str = None,
) -> None:
    q = (
        update(models.Plan)
        .where(models.Plan.id == str(plan_id))
        .values(status=status.value)
    )

    if error:
        q = q.values(error=error)

    await db.execute(q)
    await db.commit()
