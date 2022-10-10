import sys
from typing import Dict, List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import UUID4
from sqlalchemy.ext.asyncio import AsyncSession

from app import account, organization
from app.dependencies.auth import with_user_in_org
from app.dependencies.database import get_db
from app.dependencies.org import valid_org

from . import crud, models, schemas, validators

__all__ = ["router"]

router = APIRouter(prefix="/catalogs")


@router.get(
    "",
    response_model=schemas.Catalog,
    status_code=status.HTTP_200_OK,
    description="Retrieve all organization's catalogs",
    tags=["Catalog"],
    summary="Retrieve all organization's catalogs",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.Catalog,
            "description": "Ok Response",
        }
    },
)
async def index(
    page: int | None = Query(1, ge=1, le=sys.maxsize),
    limit: int | None = Query(10, gt=0, le=10),
    db: AsyncSession = Depends(get_db),
    org: organization.models.Organization = Depends(valid_org),
) -> Dict[str, int | List[models.Catalog]]:
    count = await crud.count_catalogs(db, org.id)  # type: ignore
    catalogs = await crud.get_catalogs(
        db, org.id, page=page - 1, limit=limit  # type: ignore
    )
    return {"count": count, "items": catalogs}


@router.get(
    "/by",
    response_model=List[schemas.CatalogItem],
    status_code=status.HTTP_200_OK,
    description="Retrieve organization's items by target/service and type",
    tags=["Catalog"],
    summary="Retrieve organization's catalog items by target/service and type",
    responses={
        status.HTTP_200_OK: {
            "model": List[schemas.CatalogItem],
            "description": "Ok Response",
        }
    },
)
async def get_by(
    target: str = Query(),
    service: str | None = Query(None),
    type: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    org: organization.models.Organization = Depends(valid_org),
) -> List[models.Catalog]:
    if target and not service and not type:
        return await crud.get_catalog_items_by_target(
            db, org.id, target  # type: ignore
        )
    elif target and service and not type:
        return await crud.get_catalog_items_by_target_service(
            db, org.id, target, service  # type: ignore
        )
    elif target and service and type:
        return await crud.get_catalog_items_by_target_service_and_type(
            db, org.id, target, service, type  # type: ignore
        )

    return []


@router.post(
    "",
    response_model=schemas.CatalogItem,
    status_code=status.HTTP_201_CREATED,
    description="Add a new catalog",
    tags=["Catalog"],
    summary="Add a new catalog",
    responses={
        status.HTTP_201_CREATED: {
            "model": schemas.CatalogItem,
            "description": "Created",
        },
    },
)
async def create(
    catalog: schemas.CatalogCreate,
    user: account.models.User = Depends(with_user_in_org),
    org: organization.models.Organization = Depends(valid_org),
    db: AsyncSession = Depends(get_db),
) -> models.Catalog:
    return await crud.create_catalog(
        db, org.id, catalog, user.id  # type: ignore
    )


@router.get(
    "/{catalog_id}",
    name="get_catalog",
    response_model=schemas.CatalogItem,
    status_code=status.HTTP_200_OK,
    description="Retrieve an catalog in an organinzation",
    tags=["Catalog"],
    summary="Retrieve an catalog",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.CatalogItem,
            "description": "Ok Response",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Catalog was not found",
        },
    },
)
async def get(
    catalog: models.Catalog = Depends(validators.valid_catalog),
) -> models.Catalog:
    return catalog


@router.delete(
    "/{catalog_id}",
    response_model=None,
    status_code=status.HTTP_200_OK,
    description="Delete the given catalog",
    tags=["Catalog"],
    summary="Delete the given catalog",
    responses={
        status.HTTP_200_OK: {
            "model": None,
            "description": "Ok Response",
        },
    },
)
async def delete(
    catalog_id: UUID4,
    org: organization.models.Organization = Depends(valid_org),
    db: AsyncSession = Depends(get_db),
) -> None:
    if not await crud.does_catalog_belong_to_org(
        db,
        org.id,  # type: ignore
        catalog_id,
    ):
        raise HTTPException(status.HTTP_404_NOT_FOUND)

    await crud.delete_catalog(db, catalog_id)
