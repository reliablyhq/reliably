import sys
from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import UUID4
from sqlalchemy.ext.asyncio import AsyncSession

from app import organization
from app.dependencies.database import get_db
from app.dependencies.org import valid_org

from . import crud, schemas

__all__ = ["router"]

router = APIRouter(prefix="/series")


@router.get(
    "/executions/per/experiment",
    response_model=schemas.ExecutionBreakdownSeries,
    status_code=status.HTTP_200_OK,
    description="Get experiment's executions breakdown",
    tags=["Series", "Experiment"],
    summary="Get experiment's executions breakdown",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.ExecutionBreakdownSeries,
            "description": "Ok Response",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Series for experiment was not found",
        },
    },
)
async def executions_per_experiment(
    exp_id: UUID4 = Query(),
    page: int | None = Query(1, ge=1, le=sys.maxsize),
    limit: int | None = Query(10, gt=0, le=2000),
    db: AsyncSession = Depends(get_db),
    org: organization.models.Organization = Depends(valid_org),
) -> Dict[str, Any]:
    result = await crud.get_series_by_kind(
        db,
        org.id,  # type: ignore
        "exp-executions-as-series",
        exp_id=exp_id,
        limit=limit,  # type: ignore
        page=page - 1,  # type: ignore
    )
    if not result:
        raise HTTPException(status.HTTP_404_NOT_FOUND)

    return crud.transform_series(result, page - 1, limit)  # type: ignore
