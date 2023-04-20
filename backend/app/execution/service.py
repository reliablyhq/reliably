import logging
import math
import sys
from datetime import datetime, timedelta, timezone
from typing import Annotated, Any, Dict, List, cast

from fastapi import APIRouter, Body, Depends, HTTPException, Query, status
from fastapi.responses import PlainTextResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app import account, experiment, organization, plan, series
from app.dependencies.auth import with_user_in_org
from app.dependencies.billing import must_be_within_billing_limits
from app.dependencies.database import SessionLocal, get_db
from app.dependencies.org import valid_org

from . import crud, models, schemas, validators

__all__ = ["router"]

logger = logging.getLogger()
router = APIRouter(prefix="/experiments/{exp_id}/executions")
org_exec_router = APIRouter(prefix="/executions")
plan_exec_router = APIRouter(prefix="/plans/{plan_id}/executions")


@router.get(
    "",
    response_model=schemas.Executions,
    status_code=status.HTTP_200_OK,
    description="Retrieve all exzeriment's executions",
    tags=["Execution"],
    summary="Retrieve all exzeriment's executions",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.Executions,
            "description": "Ok Response",
        }
    },
)
async def index(
    page: int | None = Query(1, ge=1, le=sys.maxsize),
    limit: int | None = Query(10, gt=0, le=10),
    db: AsyncSession = Depends(get_db),
    exp: experiment.models.Experiment = Depends(
        experiment.validators.valid_experiment
    ),
    org: organization.models.Organization = Depends(valid_org),
) -> Dict[str, int | List[models.Execution]]:
    count = int(exp.executions_count or 0)

    if not count:
        return {"count": 0, "items": []}

    page = max((page - 1) if page is not None else 0, 0)
    limit = max(limit if limit is not None else 10, 0)

    if (limit * page) > count:
        return {"count": count, "items": []}

    executions = await crud.get_executions_by_experiment(
        db, exp.id, page=limit * page, limit=limit  # type: ignore
    )

    return {"count": count, "items": executions}


@router.post(
    "",
    response_model=schemas.Execution,
    status_code=status.HTTP_201_CREATED,
    description="Add a new execution",
    tags=["Execution"],
    summary="Add a new execution",
    responses={
        status.HTTP_201_CREATED: {
            "model": schemas.Execution,
            "description": "Created",
        }
    },
)
async def create(
    exec: schemas.ExecutionCreate,
    exp: experiment.models.Experiment = Depends(
        experiment.validators.valid_experiment
    ),
    org: organization.models.Organization = Depends(valid_org),
    db: AsyncSession = Depends(get_db),
) -> models.Execution:
    await must_be_within_billing_limits("executions.concurrent", org)
    await must_be_within_billing_limits("experiment.remaining_time", org)

    fix_start_date(cast(Dict[str, Any], exec.result))
    x = await crud.create_execution(db, org.id, exp.id, exec)  # type: ignore

    async with SessionLocal() as session:
        await organization.crud.update_executions_count(
            session,
            org.id,  # type: ignore
        )

    async with SessionLocal() as session:
        await experiment.crud.update_executions_count(
            session, org.id, exp.id  # type: ignore
        )

    if exec.plan_id:
        async with SessionLocal() as session:
            p = await plan.crud.get_plan(session, exec.plan_id, status=None)
            if p:
                await plan.crud.update_executions_count(
                    session,
                    org.id,  # type: ignore
                    p.id,  # type: ignore
                )

    return x


@router.put(
    "/{exec_id}/results",
    status_code=status.HTTP_200_OK,
    description="Set execution results",
    tags=["Execution"],
    summary="Set execution results",
    responses={
        status.HTTP_200_OK: {
            "description": "Updated",
        }
    },
)
async def replace(
    result: schemas.ExecutionCreate,
    exp: experiment.models.Experiment = Depends(
        experiment.validators.valid_experiment
    ),
    exec: models.Execution = Depends(validators.valid_execution),
    org: organization.models.Organization = Depends(valid_org),
    db: AsyncSession = Depends(get_db),
) -> None:
    if not await crud.is_execution_linked_to_experiment(
        db, exp.id, exec.id  # type: ignore
    ):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    fix_start_date(
        cast(Dict[str, Any], result.result), cast(datetime, exec.created_date)
    )
    await crud.update_execution_result(
        db, org.id, exp.id, exec.id, result  # type: ignore
    )


@router.get(
    "/{exec_id}/state",
    response_model=schemas.ExecutionTerminateState
    | schemas.ExecutionPauseState
    | schemas.ExecutionPendingState
    | schemas.ExecutionRunningState
    | schemas.ExecutionFinishedState
    | schemas.ExecutionResumeState,
    status_code=status.HTTP_200_OK,
    description="Get execution user state",
    tags=["Execution"],
    summary="Get execution user state",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.ExecutionTerminateState
            | schemas.ExecutionPauseState
            | schemas.ExecutionPendingState
            | schemas.ExecutionRunningState
            | schemas.ExecutionFinishedState
            | schemas.ExecutionResumeState,
            "description": "Ok",
        }
    },
)
async def get_user_state(
    exp: experiment.models.Experiment = Depends(
        experiment.validators.valid_experiment
    ),
    exec: models.Execution = Depends(validators.valid_execution),
    org: organization.models.Organization = Depends(valid_org),
    db: AsyncSession = Depends(get_db),
) -> Dict[str, Any] | None:
    if not await crud.is_execution_linked_to_experiment(
        db, exp.id, exec.id  # type: ignore
    ):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return await crud.get_user_state(db, org.id, exec.id)  # type: ignore


@router.put(
    "/{exec_id}/state",
    status_code=status.HTTP_200_OK,
    description="Set execution user state",
    tags=["Execution"],
    summary="Set execution user state",
    responses={
        status.HTTP_200_OK: {
            "description": "Updated",
        }
    },
)
async def set_user_state(
    state: Annotated[
        schemas.ExecutionTerminateState
        | schemas.ExecutionPauseState
        | schemas.ExecutionPendingState
        | schemas.ExecutionRunningState
        | schemas.ExecutionFinishedState
        | schemas.ExecutionResumeState,
        Body(embed=False),
    ],
    user: account.models.User = Depends(with_user_in_org),
    exp: experiment.models.Experiment = Depends(
        experiment.validators.valid_experiment
    ),
    exec: models.Execution = Depends(validators.valid_execution),
    org: organization.models.Organization = Depends(valid_org),
    db: AsyncSession = Depends(get_db),
) -> None:
    if not await crud.is_execution_linked_to_experiment(
        db, exp.id, exec.id  # type: ignore
    ):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    if state.current in ("terminate", "pause", "resume"):
        state.user = schemas.ExecutionStateUser(  # type: ignore
            name=user.username, id=str(user.id)
        )

    await crud.set_user_state(db, org.id, exec.id, state.dict())  # type: ignore

    async with SessionLocal() as session:
        await organization.crud.update_running_executions_count(
            session,
            org.id,  # type: ignore
        )

    if state.current in ("pending", "running", "finished") and state.plan_id:
        async with SessionLocal() as session:
            await plan.crud.update_executions_count(
                session, org.id, state.plan_id  # type: ignore
            )

    if state.current == "finished":
        journal = cast(Dict, exec.result)
        fix_end_date(journal)

        # we don't use the journal duration because it doesn't take any
        # postprocessing into account. So any control that was running after
        # the experiment finishes is ignor
        start = cast(datetime, exec.created_date).replace(tzinfo=timezone.utc)
        end = datetime.utcnow().replace(tzinfo=timezone.utc)
        duration = math.ceil((end - start).total_seconds() / 60.0)

        async with SessionLocal() as session:
            await organization.crud.update_consumed_minutes(
                session, org.id, duration  # type: ignore
            )

        await series.crud.experiment.consume_execution(
            org.id,  # type: ignore
            exp.id,  # type: ignore
            exec.id,  # type: ignore
            exec.plan_id,  # type: ignore
            journal,
        )

        await series.crud.org.consume_execution(
            org.id,  # type: ignore
            exp.id,  # type: ignore
            exec.id,  # type: ignore
            journal,
        )


@router.get(
    "/{exec_id}",
    response_model=schemas.Execution,
    status_code=status.HTTP_200_OK,
    description="Retrieve an execution in an organinzation",
    tags=["Execution"],
    summary="Retrieve an execution",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.Execution,
            "description": "Ok Response",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Token was not found",
        },
    },
)
async def get(
    exec: models.Execution = Depends(validators.valid_execution),
) -> models.Execution:
    return exec


@router.get(
    "/{exec_id}/log",
    status_code=status.HTTP_200_OK,
    description="Retrieve an execution's log",
    tags=["Execution"],
    summary="Retrieve an execution's log",
    responses={
        status.HTTP_200_OK: {
            "description": "Ok Response",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Execution was not found",
        },
    },
)
async def get_log(
    exec: models.Execution = Depends(validators.valid_execution),
) -> PlainTextResponse:
    return PlainTextResponse(content=cast(str, exec.log))


@router.get(
    "/{exec_id}/results",
    response_model=Dict[str, Any],
    status_code=status.HTTP_200_OK,
    description="Retrieve an execution's result",
    tags=["Execution"],
    summary="Retrieve an execution's result",
    responses={
        status.HTTP_200_OK: {
            "model": Dict[str, Any],
            "description": "Ok Response",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Execution was not found",
        },
    },
)
async def get_result(
    exec: models.Execution = Depends(validators.valid_execution),
) -> Dict[str, Any]:
    return cast(Dict[str, Any], exec.result)


@router.delete(
    "/{exec_id}",
    response_model=None,
    status_code=status.HTTP_200_OK,
    description="Delete the given execution",
    tags=["Execution"],
    summary="Delete the given execution",
    responses={
        status.HTTP_200_OK: {
            "model": None,
            "description": "Ok Response",
        },
    },
)
async def delete(
    exp: experiment.models.Experiment = Depends(
        experiment.validators.valid_experiment
    ),
    exec: models.Execution = Depends(validators.valid_execution),
    org: organization.models.Organization = Depends(valid_org),
    db: AsyncSession = Depends(get_db),
) -> None:
    try:
        await series.crud.experiment.drop_execution(
            org.id, exp.id, exec.id, exec.result  # type: ignore
        )
    finally:
        await crud.delete_execution(db, exec.id)  # type: ignore

    async with SessionLocal() as session:
        await experiment.crud.update_executions_count(
            session, org.id, exp.id  # type: ignore
        )

    async with SessionLocal() as session:
        await organization.crud.update_executions_count(
            session,
            org.id,  # type: ignore
        )

    async with SessionLocal() as session:
        await organization.crud.update_running_executions_count(
            session,
            org.id,  # type: ignore
        )

    if exec.plan_id:
        async with SessionLocal() as session:
            p = await plan.crud.get_plan(
                session, exec.plan_id, status=None  # type: ignore
            )
            if p:
                await plan.crud.update_executions_count(
                    session, org.id, p.id  # type: ignore
                )


@org_exec_router.get(
    "",
    response_model=schemas.Executions,
    status_code=status.HTTP_200_OK,
    description="Retrieve all organization's executions",
    tags=["Execution"],
    summary="Retrieve all organization's executions",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.Executions,
            "description": "Ok Response",
        }
    },
)
async def index_by_org(
    page: int | None = Query(1, ge=1, le=sys.maxsize),
    limit: int | None = Query(10, gt=0, le=10),
    db: AsyncSession = Depends(get_db),
    org: organization.models.Organization = Depends(valid_org),
) -> Dict[str, int | List[models.Execution]]:
    count = int(org.executions_count)

    if not count:
        return {"count": 0, "items": []}

    page = max((page - 1) if page is not None else 0, 0)
    limit = max(limit if limit is not None else 10, 0)

    if (limit * page) > count:
        return {"count": count, "items": []}

    executions = await crud.get_executions_by_org(
        db, org.id, page=limit * page, limit=limit  # type: ignore
    )
    return {"count": count, "items": executions}


@plan_exec_router.get(
    "",
    response_model=schemas.Executions,
    status_code=status.HTTP_200_OK,
    description="Retrieve all plan's executions",
    tags=["Execution"],
    summary="Retrieve all plan's executions",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.Executions,
            "description": "Ok Response",
        }
    },
)
async def index_by_plan(
    page: int | None = Query(1, ge=1, le=sys.maxsize),
    limit: int | None = Query(10, gt=0, le=10),
    db: AsyncSession = Depends(get_db),
    plan: plan.models.Plan = Depends(plan.validators.valid_plan),
) -> Dict[str, int | List[models.Execution]]:
    count = int(plan.executions_count or 0)

    if not count:
        return {"count": 0, "items": []}

    page = max((page - 1) if page is not None else 0, 0)
    limit = max(limit if limit is not None else 10, 0)

    if (limit * page) > count:
        return {"count": count, "items": []}

    executions = await crud.get_executions_by_plan(
        db, plan.id, page=limit * page, limit=limit  # type: ignore
    )
    return {"count": count, "items": executions}


################################################################################
# Private functions
################################################################################
def parse_ts(ts: str | None) -> datetime | None:
    if not ts:
        return None

    try:
        return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S.%f").replace(
            tzinfo=timezone.utc
        )
    except Exception:  # nosec
        pass

    return None


def fix_date(
    target: str, journal: Dict[str, Any], created_date: datetime | None = None
) -> None:
    reset_it_with: datetime | None = None
    d = parse_ts(journal.get(target))
    now = datetime.utcnow().replace(tzinfo=timezone.utc)

    if not d:
        if not created_date:
            reset_it_with = now
        else:
            reset_it_with = created_date.replace(tzinfo=timezone.utc)

    # maybe someone is trying to be sneaky and fake the start date
    elif (target == "start" and created_date) and (d > created_date):
        reset_it_with = created_date.replace(tzinfo=timezone.utc)

    elif not created_date:
        if target == "start" and d > now:
            reset_it_with = now
        elif target == "end" and not ((d - timedelta(seconds=10)) < d < now):
            reset_it_with = now

    if reset_it_with:
        journal[target] = reset_it_with.replace(tzinfo=None).isoformat()
        logger.warning(f"Resetting journal date to {journal[target]}")


def fix_start_date(
    journal: Dict[str, Any], created_date: datetime | None = None
) -> None:
    return fix_date("start", journal, created_date)


def fix_end_date(journal: Dict[str, Any]) -> None:
    return fix_date("end", journal)
