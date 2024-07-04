from typing import List, cast

import orjson
from pydantic import UUID4
from sqlalchemy import delete, desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from reliably_app.snapshot import models, schemas

__all__ = [
    "does_snapshot_belong_to_org",
    "create_snapshot",
    "get_snapshot",
    "get_snapshots",
    "delete_snapshot",
    "count_snapshots",
    
]


async def create_snapshot(
    db: AsyncSession,
    org_id: UUID4,
    user_id: UUID4,
    agent_id: UUID4 | None,
    snapshot: schemas.SnapshotBase,
) -> models.Snapshot:
    db_snapshot = models.Snapshot(
        org_id=str(org_id),
        user_id=str(user_id),
        agent_id=str(agent_id) if agent_id else None,
        snapshot=orjson.loads(snapshot.snapshot.model_dump_json()),
    )
    db.add(db_snapshot)
    await db.commit()

    return db_snapshot


async def count_snapshots(db: AsyncSession, org_id: UUID4) -> int:
    return (
        await db.execute(
            select(func.count(models.Snapshot.id)).where(
                models.Snapshot.org_id == str(org_id)
            )
        )
    ).scalar_one()


async def get_snapshot(
    db: AsyncSession, snapshot_id: UUID4
) -> models.Snapshot | None:
    return cast(
        models.Snapshot, await db.get(models.Snapshot, str(snapshot_id))
    )


async def get_latest_snapshot(
    db: AsyncSession, org_id: UUID4
) -> models.Snapshot | None:
    results = await db.execute(
        select(models.Snapshot)
        .where(models.Snapshot.org_id == str(org_id))
        .order_by(desc(models.Snapshot.created_date))
        .limit(1)
    )
    return results.scalars().first()


async def get_snapshots(
    db: AsyncSession, org_id: UUID4, page: int = 0, limit: int = 10
) -> List[models.Snapshot]:
    results = await db.execute(
        select(models.Snapshot)
        .where(models.Snapshot.org_id == str(org_id))
        .order_by(desc(models.Snapshot.created_date))
        .offset(page)
        .limit(limit)
    )
    return results.scalars().all()


async def delete_snapshot(db: AsyncSession, snapshot_id: UUID4) -> None:
    await db.execute(
        delete(models.Snapshot).where(models.Snapshot.id == str(snapshot_id))
    )
    await db.commit()


async def does_snapshot_belong_to_org(
    db: AsyncSession,
    org_id: UUID4,
    snapshot_id: UUID4,
) -> bool:
    result = await db.execute(
        select(models.Snapshot)
        .where(models.Snapshot.id == str(snapshot_id))
        .where(models.Snapshot.org_id == str(org_id))
    )
    return result.scalar() is not None
