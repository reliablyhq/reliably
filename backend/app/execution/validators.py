from fastapi import Depends, HTTPException, status
from pydantic import UUID4
from sqlalchemy.ext.asyncio import AsyncSession

from app import experiment
from app.dependencies.database import get_db

from . import crud, models

__all__ = ["valid_execution"]


async def valid_execution(
    exec_id: UUID4,
    exp: experiment.models.Experiment = Depends(
        experiment.validators.valid_experiment
    ),
    db: AsyncSession = Depends(get_db),
) -> models.Execution:
    if not await crud.is_execution_linked_to_experiment(
        db, exp.id, exec_id  # type: ignore
    ):
        raise HTTPException(status.HTTP_404_NOT_FOUND)

    exec = await crud.get_execution(db, exec_id)
    if not exec:  # pragma: no cover
        raise HTTPException(status.HTTP_404_NOT_FOUND)  # noqa

    return exec
