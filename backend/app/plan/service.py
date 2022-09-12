import sys
from typing import Dict, List

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import UUID4
from sqlalchemy.ext.asyncio import AsyncSession

from app import organization
from app.dependencies.database import get_db
from app.dependencies.org import valid_org

from . import crud, errors, models, schemas

__all__ = ["router"]

router = APIRouter(prefix="/plans")


@router.get(
    "",
    response_model=schemas.Plans,
    status_code=status.HTTP_200_OK,
    description="Retrieve all organization's plans",
    tags=["Plan"],
    summary="Retrieve all organization's plans",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.Plans,
            "description": "Ok Response",
        }
    },
)
async def index(
    page: int | None = Query(0, gt=0, le=sys.maxsize),
    limit: int | None = Query(10, gt=0, le=10),
    db: AsyncSession = Depends(get_db),
    org: organization.models.Organization = Depends(valid_org),
) -> Dict[str, int | List[models.Plan]]:
    plans = await crud.get_plans(db, org.id, page=page, limit=limit)
    count = await crud.count_plans(db, org.id)
    return {
        "count": count,
        "items": plans
    }


@router.post(
    "",
    response_model=schemas.Plan,
    status_code=status.HTTP_201_CREATED,
    description="Add a new plan",
    tags=["Plan"],
    summary="Add a new plan",
    responses={
        status.HTTP_201_CREATED: {
            "model": schemas.Plan,
            "description": "Created",
        },
        status.HTTP_409_CONFLICT: {
            "model": str,
            "description": "Name already used",
        },
    },
)
async def create(
    plan: schemas.PlanCreate,
    org: organization.models.Organization = Depends(valid_org),
    db: AsyncSession = Depends(get_db),
) -> models.Plan:
    return await crud.create_plan(
        db, org.id, plan
    )


@router.get(
    "/{plan_id}",
    response_model=schemas.Plan,
    status_code=status.HTTP_200_OK,
    description="Retrieve an plan in an organinzation",
    tags=["Plan"],
    summary="Retrieve an plan",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.Plan,
            "description": "Ok Response",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Token was not found",
        },
    },
)
async def get(
    plan_id: UUID4,
    org: organization.models.Organization = Depends(valid_org),
    db: AsyncSession = Depends(get_db),
) -> schemas.Plan:
    if not await crud.does_plan_belong_to_org(
        db, org.id, plan_id
    ):
        raise HTTPException(status.HTTP_404_NOT_FOUND)

    plan = await crud.get_plan(db, plan_id)
    if not plan:  # pragma: no cover
        raise HTTPException(status.HTTP_404_NOT_FOUND)

    return plan


@router.delete(
    "/{plan_id}",
    response_model=None,
    status_code=status.HTTP_200_OK,
    description="Delete the given plan",
    tags=["Plan"],
    summary="Delete the given plan",
    responses={
        status.HTTP_200_OK: {
            "model": None,
            "description": "Ok Response",
        },
    },
)
async def delete(
    plan_id: UUID4,
    org: organization.models.Organization = Depends(valid_org),
    db: AsyncSession = Depends(get_db),
) -> None:
    if not await crud.does_plan_belong_to_org(
        db, org.id, plan_id
    ):
        raise HTTPException(status.HTTP_404_NOT_FOUND)

    await crud.delete_plan(db, plan_id)
