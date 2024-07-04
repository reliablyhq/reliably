import sys
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import UUID4
from sqlalchemy.ext.asyncio import AsyncSession

from reliably_app import account, agent, environment, integration, organization
from reliably_app.dependencies.auth import with_user_in_org
from reliably_app.dependencies.database import get_db
from reliably_app.dependencies.org import valid_org
from reliably_app.snapshot import crud, models, schemas, validators
from reliably_app.snapshot.tasks import generate_snapshot, query_snapshot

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
) -> models.Snapshot | None:
    return await crud.get_latest_snapshot(db, org.id)  # type: ignore


@router.get(
    "/summary",
    response_model=schemas.SnapshotSummaries,
    status_code=status.HTTP_200_OK,
    description="Get a list of snapshots summaries",
    tags=["Snapshot"],
    summary="Get a list of snapshots summaries",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.Snapshot,
            "description": "Ok Response",
        }
    },
)
async def summaries(
    page: int | None = Query(1, ge=1, le=sys.maxsize),
    limit: int | None = Query(10, gt=0, le=10),
    db: AsyncSession = Depends(get_db),
    org: organization.models.Organization = Depends(valid_org),
) -> Dict[str, int | List[models.Snapshot]]:
    count = await crud.count_snapshots(db, org.id)  # type: ignore

    if not count:
        return {"count": 0, "items": []}

    page = max((page - 1) if page is not None else 0, 0)
    limit = max(limit if limit is not None else 10, 0)

    if (limit * page) > count:
        return {"count": count, "items": []}

    snapshots = await crud.get_snapshots(
        db,
        org.id,  # type: ignore
        page=limit * page,
        limit=limit,
    )

    return {"count": count, "items": snapshots}


@router.get(
    "/current",
    response_model=List[Any],
    status_code=status.HTTP_200_OK,
    description="Query the latest snapshot",
    tags=["Snapshot"],
    summary="Query the latest snapshot",
    responses={
        status.HTTP_200_OK: {
            "model": List[Any],
            "description": "Ok Response",
        }
    },
)
async def current_resource_value(
    path: str = Query(),
    db: AsyncSession = Depends(get_db),
    org: organization.models.Organization = Depends(valid_org),
) -> List[Any]:
    snapshot = await crud.get_latest_snapshot(db, org.id)  # type: ignore
    if not snapshot:
        raise HTTPException(status.HTTP_404_NOT_FOUND)

    return query_snapshot(
        schemas.Snapshot.model_validate(snapshot, from_attributes=True), path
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
    create: schemas.SnapshotCreate,
    user: account.models.User = Depends(with_user_in_org),
    org: organization.models.Organization = Depends(valid_org),
    db: AsyncSession = Depends(get_db),
) -> models.Snapshot:
    if create.agent_id:
        await agent.validators.valid_agent(create.agent_id, org, db)

    integration_id = create.integration_id

    intg = await integration.crud.get_integration(db, integration_id)
    if not intg:  # pragma: no cover
        raise HTTPException(status.HTTP_404_NOT_FOUND)

    intr = integration.schemas.Integration.model_validate(
        intg, from_attributes=True
    )
    env = await environment.crud.get_environment(db, intr.environment_id)
    e = environment.schemas.Environment.model_validate(
        env, from_attributes=True
    )

    snapshot = await generate_snapshot(
        intr.vendor,  # type: ignore
        environment=e,
        org_id=org.id,  # type: ignore
        user_id=user.id,  # type: ignore
    )

    if not snapshot:
        raise HTTPException(status.HTTP_400_BAD_REQUEST)

    return await crud.create_snapshot(
        db, org.id, user.id, snapshot.agent_id, snapshot  # type: ignore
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
