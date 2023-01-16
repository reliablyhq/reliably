import logging

from pydantic import UUID4
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import SessionLocal

from .. import models

__all__ = [
    "initialize_org_series",
    "has_org_series",
    "delete_org_series",
]
logger = logging.getLogger()


async def initialize_org_series(org_id: UUID4) -> None:
    async with SessionLocal() as db:
        db.add(
            models.Series(
                kind="org-executions-dist-per-day",
                org_id=org_id,
                experiment_id=None,
                execution_id=None,
                plan_id=None,
                data=[],
            )
        )

        db.add(
            models.Series(
                kind="org-contributions-for-experiments",
                org_id=org_id,
                experiment_id=None,
                execution_id=None,
                plan_id=None,
                data={},
            )
        )

        db.add(
            models.Series(
                kind="org-contributions-for-executions",
                org_id=org_id,
                experiment_id=None,
                execution_id=None,
                plan_id=None,
                data={},
            )
        )

        await db.commit()


async def has_org_series(db: AsyncSession, org_id: UUID4) -> bool:
    q = select(models.Series.id).where(models.Series.org_id == str(org_id))
    q = q.limit(1)

    return (await db.execute(q)).scalars().first() is not None


async def delete_org_series(db: AsyncSession, org_id: UUID4) -> None:
    q = delete(models.Series)
    q = q.where(models.Series.org_id == str(org_id))

    await db.execute(q)
    await db.commit()
