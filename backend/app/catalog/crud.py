from typing import List, cast

import orjson
from pydantic import UUID4
from sqlalchemy import asc, delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from . import models, schemas

__all__ = [
    "does_catalog_belong_to_org",
    "create_catalog",
    "get_catalog",
    "get_catalogs",
    "delete_catalog",
    "count_catalogs",
    "get_catalog_items_by_target",
    "get_catalog_items_by_target_service",
    "get_catalog_items_by_target_service_and_type",
]


async def create_catalog(
    db: AsyncSession,
    org_id: UUID4,
    manifest: schemas.CatalogCreate,
    user_id: UUID4 | None = None,
) -> models.Catalog:
    db_catalog = models.Catalog(
        org_id=str(org_id),
        user_id=str(user_id) if user_id else None,
        manifest=orjson.loads(manifest.json(by_alias=True)),
    )
    db.add(db_catalog)
    await db.commit()

    return db_catalog


async def count_catalogs(db: AsyncSession, org_id: UUID4) -> int:
    return (
        await db.execute(
            select(func.count(models.Catalog.id)).where(
                models.Catalog.org_id == str(org_id)
            )
        )
    ).scalar_one()


async def get_catalog(
    db: AsyncSession, catalog_id: UUID4
) -> models.Catalog | None:
    return cast(models.Catalog, await db.get(models.Catalog, str(catalog_id)))


async def get_catalogs(
    db: AsyncSession, org_id: UUID4, page: int = 0, limit: int = 10
) -> List[models.Catalog]:
    results = await db.execute(
        select(models.Catalog)
        .where(models.Catalog.org_id == str(org_id))
        .order_by(
            asc(
                models.Catalog.manifest["metadata"]["labels"][
                    "reliably.com/target"
                ].astext
            )
        )
        .offset(page)
        .limit(limit)
    )
    return results.scalars().all()


async def delete_catalog(db: AsyncSession, catalog_id: UUID4) -> None:
    await db.execute(
        delete(models.Catalog).where(models.Catalog.id == str(catalog_id))
    )
    await db.commit()


async def does_catalog_belong_to_org(
    db: AsyncSession,
    org_id: UUID4,
    catalog_id: UUID4,
) -> bool:
    result = await db.execute(
        select(models.Catalog)
        .where(models.Catalog.id == str(catalog_id))
        .where(models.Catalog.org_id == str(org_id))
    )
    return result.scalar() is not None


async def get_catalog_items_by_target(
    db: AsyncSession, org_id: UUID4, target: str
) -> List[models.Catalog]:
    results = await db.execute(
        select(models.Catalog)
        .where(models.Catalog.org_id == str(org_id))
        .where(
            models.Catalog.manifest["metadata"]["labels"][
                "reliably.com/target"
            ].astext
            == target
        )
    )
    return results.scalars().all()


async def get_catalog_items_by_target_service(
    db: AsyncSession, org_id: UUID4, target: str, service: str
) -> List[models.Catalog]:
    results = await db.execute(
        select(models.Catalog)
        .where(models.Catalog.org_id == str(org_id))
        .where(
            models.Catalog.manifest["metadata"]["labels"][
                "reliably.com/target"
            ].astext
            == target
        )
        .where(
            models.Catalog.manifest["metadata"]["labels"][
                "reliably.com/service"
            ].astext
            == service
        )
    )
    return results.scalars().all()


async def get_catalog_items_by_target_service_and_type(
    db: AsyncSession, org_id: UUID4, target: str, service: str, type: str
) -> List[models.Catalog]:
    results = await db.execute(
        select(models.Catalog)
        .where(models.Catalog.org_id == str(org_id))
        .where(
            models.Catalog.manifest["metadata"]["labels"][
                "reliably.com/target"
            ].astext
            == target
        )
        .where(
            models.Catalog.manifest["metadata"]["labels"][
                "reliably.com/service"
            ].astext
            == service
        )
        .where(models.Catalog.manifest["spec"]["type"].astext == type)
    )
    return results.scalars().all()
