import logging
from datetime import datetime, timezone
from typing import List, cast

import orjson
from croniter import croniter
from pydantic import UUID4
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from reliably_app.database import SessionLocal
from reliably_app.job import models, schemas

__all__ = [
    "create_job",
    "count_jobs",
    "get_job",
    "get_jobs",
]
logger = logging.getLogger("reliably_app")


async def create_job(
    db: AsyncSession,
    org_id: UUID4,
    job: schemas.JobCreate,
) -> models.Job:
    db_job = models.Job(
        org_id=str(org_id),
        claimed=False,
        user_id=job.user_id,
        next_run_date=job.next_run_date,
        definition=orjson.loads(job.definition.json()),
    )
    db.add(db_job)
    await db.commit()

    return db_job


async def count_jobs(db: AsyncSession, org_id: UUID4) -> int:
    return (
        await db.execute(
            select(func.count(models.Job.id)).where(
                models.Job.org_id == str(org_id)
            )
        )
    ).scalar_one()


async def get_job(db: AsyncSession, job_id: UUID4 | str) -> models.Job | None:
    return cast(models.Job, await db.get(models.Job, str(job_id)))


async def get_jobs(
    db: AsyncSession, org_id: UUID4, page: int = 0, limit: int = 10
) -> List[models.Job]:
    results = await db.execute(
        select(models.Job)
        .where(models.Job.org_id == str(org_id))
        .offset(page)
        .limit(limit)
    )
    return results.scalars().all()


async def claim_job(db: AsyncSession, job_id: str) -> None:
    await db.execute(
        update(models.Job).where(models.Job.id == job_id).values(claimed=True)
    )

    await db.commit()


async def run_next_at(db: AsyncSession, job_id: str, dt: datetime) -> None:
    await db.execute(
        update(models.Job)
        .where(models.Job.id == job_id)
        .values(next_run_date=dt)
    )

    await db.commit()


async def get_next_jobs(db: AsyncSession, d: datetime) -> List[UUID4]:
    results = await db.execute(
        select(models.Job.id)
        .where(models.Job.next_run_date == d)
        .where(models.Job.claimed == False)  # noqa
    )

    return results.scalars().all()


async def enqueue_job(org_id: UUID4, job: schemas.JobCreate) -> None:
    async with SessionLocal() as db:
        logger.info("Enqueuing new job")

        if not job.next_run_date:
            dt = get_next_run_at_datetime(job.pattern)
            job.next_run_date = dt

        db_job = await create_job(db, org_id, job)

        logger.info(f"Job {str(db_job.id)} enqueued")


async def schedule_next(job_id: str, pattern: str) -> None:
    run_at = get_next_run_at_datetime(pattern)
    logger.info(f"Scheduling Job {job_id} next run at {run_at}")

    async with SessionLocal() as db:
        await run_next_at(db, job_id, run_at)


def get_next_run_at_datetime(pattern: str) -> datetime:
    utcnow = datetime.utcnow().astimezone(tz=timezone.utc)
    iter = croniter(pattern, utcnow, ret_type=datetime)
    run_at: datetime = next(iter)
    return run_at.replace(second=0, microsecond=0)
