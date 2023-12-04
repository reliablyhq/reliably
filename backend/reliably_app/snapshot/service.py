import sys
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import UUID4
from sqlalchemy.ext.asyncio import AsyncSession

from reliably_app import account, agent, organization
from reliably_app.dependencies.auth import with_user_in_org
from reliably_app.dependencies.database import get_db
from reliably_app.dependencies.org import valid_org
from reliably_app.snapshot import crud, models, schemas, validators

__all__ = ["router"]

router = APIRouter(prefix="/snapshots")


@router.get(
    "",
    response_model=schemas.Snapshots,
    status_code=status.HTTP_200_OK,
    description="Retrieve all organization's systems snapshots",
    tags=["Snapshot"],
    summary="Retrieve all organization's snapshots",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.Snapshots,
            "description": "Ok Response",
        }
    },
)
async def index(
    page: int | None = Query(1, ge=1, le=sys.maxsize),
    limit: int | None = Query(10, gt=0, le=10),
    db: AsyncSession = Depends(get_db),
    org: organization.models.Organization = Depends(valid_org),
) -> Dict[str, int | List[models.Snapshot]]:
    count = await crud.count_snapshots(db, org.id)  # type: ignore
    snapshots = await crud.get_snapshots(
        db, org.id, page=page - 1, limit=limit  # type: ignore
    )
    return {"count": count, "items": snapshots}


@router.get(
    "/latest",
    response_model=schemas.Snapshot,
    status_code=status.HTTP_200_OK,
    description="Get the most recent snapshot",
    tags=["Snapshot"],
    summary="Get the most recent snapshot",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.Snapshot,
            "description": "Ok Response",
        }
    },
)
async def latest_snaphot(
    db: AsyncSession = Depends(get_db),
    org: organization.models.Organization = Depends(valid_org),
) -> Dict[str, int | List[models.Snapshot]]:
    return await crud.get_latest_snapshot(db, org.id)  # type: ignore


@router.get(
    "/current",
    response_model=List[Any],
    status_code=status.HTTP_200_OK,
    description="Get current values for an argument name",
    tags=["Snapshot"],
    summary="Get current values for an argument name",
    responses={
        status.HTTP_200_OK: {
            "model": List[Any],
            "description": "Ok Response",
        }
    },
)
async def current_arg_values(
    provider: str = Query(),
    resource_type: str = Query(),
    resource_name: str | None = Query(None),
    argname: str = Query(),
    db: AsyncSession = Depends(get_db),
    org: organization.models.Organization = Depends(valid_org),
) -> List[Any]:
    return await crud.get_snapshot_item_values(
        db, org.id, provider, resource_type, argname, resource_name  # type: ignore
    )


@router.post(
    "",
    response_model=schemas.Snapshot,
    status_code=status.HTTP_201_CREATED,
    description="Add a new snapshot",
    tags=["Snapshot"],
    summary="Add a new snapshot",
    responses={
        status.HTTP_201_CREATED: {
            "model": schemas.Snapshot,
            "description": "Created",
        },
    },
)
async def create(
    snapshot: schemas.SnapshotCreate,
    user: account.models.User = Depends(with_user_in_org),
    org: organization.models.Organization = Depends(valid_org),
    db: AsyncSession = Depends(get_db),
) -> models.Snapshot:
    if snapshot.agent_id:
        await agent.validators.valid_agent(snapshot.agent_id, org, db)

    return await crud.create_snapshot(
        db, org.id, user.id, snapshot.agent_id, snapshot.snapshot  # type: ignore
    )


@router.get(
    "/{snapshot_id}",
    name="get_snapshot",
    response_model=schemas.Snapshot,
    status_code=status.HTTP_200_OK,
    description="Retrieve an snapshot in an organinzation",
    tags=["Snapshot"],
    summary="Retrieve an snapshot",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.Snapshot,
            "description": "Ok Response",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Snapshot was not found",
        },
    },
)
async def get(
    snapshot: models.Snapshot = Depends(validators.valid_snapshot),
) -> models.Snapshot:
    return snapshot


@router.delete(
    "/{snapshot_id}",
    response_model=None,
    status_code=status.HTTP_200_OK,
    description="Delete the given snapshot",
    tags=["Snapshot"],
    summary="Delete the given snapshot",
    responses={
        status.HTTP_200_OK: {
            "model": None,
            "description": "Ok Response",
        },
    },
)
async def delete(
    snapshot_id: UUID4,
    org: organization.models.Organization = Depends(valid_org),
    db: AsyncSession = Depends(get_db),
) -> None:
    if not await crud.does_snapshot_belong_to_org(
        db,
        org.id,  # type: ignore
        snapshot_id,
    ):
        raise HTTPException(status.HTTP_404_NOT_FOUND)

    await crud.delete_snapshot(db, snapshot_id)
