from typing import List, cast

import orjson
from pydantic import UUID4
from sqlalchemy import asc, delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from reliably_app.environment import models, schemas

__all__ = [
    "does_environment_belong_to_org",
    "create_environment",
    "get_environment",
    "get_environments",
    "delete_environment",
    "count_environments",
]


async def create_environment(
    db: AsyncSession,
    org_id: UUID4,
    env: schemas.EnvironmentCreate,
    used_for: str = "plan",
) -> models.Environment:
    db_env = models.Environment(
        name=env.name,
        org_id=org_id,
        envvars=orjson.loads(env.envvars.model_dump_json()),
        secrets=env.secrets,
        used_for=used_for,
    )
    db.add(db_env)
    await db.commit()

    return db_env


async def count_environments(
    db: AsyncSession, org_id: UUID4, used_for: str = "plan"
) -> int:
    return (
        await db.execute(
            select(func.count(models.Environment.id))
            .where(models.Environment.org_id == str(org_id))
            .where(models.Environment.used_for == used_for)
        )
    ).scalar_one()


async def get_environment(
    db: AsyncSession, env_id: UUID4
) -> models.Environment | None:
    return cast(
        models.Environment, await db.get(models.Environment, str(env_id))
    )


async def get_environments(
    db: AsyncSession,
    org_id: UUID4,
    page: int = 0,
    limit: int = 10,
    used_for: str = "plan",
) -> List[models.Environment]:
    results = await db.execute(
        select(models.Environment)
        .where(models.Environment.org_id == str(org_id))
        .where(models.Environment.used_for == used_for)
        .order_by(asc(models.Environment.name))
        .offset(page)
        .limit(limit)
    )
    return results.scalars().all()


async def delete_environment(db: AsyncSession, env_id: UUID4) -> None:
    await db.execute(
        delete(models.Environment).where(models.Environment.id == str(env_id))
    )
    await db.commit()


async def does_environment_belong_to_org(
    db: AsyncSession,
    org_id: UUID4,
    env_id: UUID4,
) -> bool:
    result = await db.execute(
        select(models.Environment)
        .where(models.Environment.id == str(env_id))
        .where(models.Environment.org_id == str(org_id))
    )
    return result.scalar() is not None


async def set_environment(
    db: AsyncSession,
    env_id: UUID4,
    new_env: schemas.Environment,
) -> None:
    await db.execute(
        update(models.Environment)
        .where(models.Environment.id == str(env_id))
        .values(
            envvars=orjson.loads(new_env.envvars.json()),
            secrets=new_env.secrets,
        )
    )
    await db.commit()
