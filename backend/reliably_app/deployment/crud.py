from typing import List, cast

import orjson
from pydantic import UUID4
from sqlalchemy import asc, delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from reliably_app.deployment import errors, models, schemas

__all__ = [
    "does_deployment_belong_to_org",
    "create_deployment",
    "get_deployment",
    "get_deployments",
    "delete_deployment",
    "count_deployments",
]


async def create_deployment(
    db: AsyncSession, org_id: UUID4, dep: schemas.DeploymentCreate
) -> models.Deployment:
    schemas.encrypt_before_storing(dep)

    df = orjson.loads(dep.definition.json())
    db_dep = models.Deployment(name=dep.name, org_id=org_id, definition=df)
    try:
        db.add(db_dep)
        await db.commit()
    except IntegrityError:
        raise errors.DeploymentAlreadyExistsError()

    return db_dep


async def count_deployments(db: AsyncSession, org_id: UUID4) -> int:
    return (
        await db.execute(
            select(func.count(models.Deployment.id)).where(
                models.Deployment.org_id == str(org_id)
            )
        )
    ).scalar_one()


async def get_deployment(
    db: AsyncSession, dep_id: UUID4
) -> models.Deployment | None:
    return cast(models.Deployment, await db.get(models.Deployment, str(dep_id)))


async def get_deployments(
    db: AsyncSession, org_id: UUID4, page: int = 0, limit: int = 10
) -> List[models.Deployment]:
    results = await db.execute(
        select(models.Deployment)
        .where(models.Deployment.org_id == str(org_id))
        .order_by(asc(models.Deployment.name))
        .offset(page)
        .limit(limit)
    )
    return results.scalars().all()


async def delete_deployment(db: AsyncSession, dep_id: UUID4) -> None:
    await db.execute(
        delete(models.Deployment).where(models.Deployment.id == str(dep_id))
    )
    await db.commit()


async def does_deployment_belong_to_org(
    db: AsyncSession,
    org_id: UUID4,
    dep_id: UUID4,
) -> bool:
    result = await db.execute(
        select(models.Deployment.id)
        .where(models.Deployment.id == str(dep_id))
        .where(models.Deployment.org_id == str(org_id))
    )
    return result.scalar() is not None
