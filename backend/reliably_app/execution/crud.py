from typing import Any, Dict, List, cast

from pydantic import UUID4
from sqlalchemy import asc, delete, desc, func, select, update
from sqlalchemy.engine import Row
from sqlalchemy.ext.asyncio import AsyncSession

from reliably_app.database import DictBundle
from reliably_app.execution import models, schemas

__all__ = [
    "does_execution_belong_to_org",
    "is_execution_linked_to_experiment",
    "create_execution",
    "get_execution",
    "get_executions_by_org",
    "get_executions_by_experiment",
    "get_executions_by_plan",
    "delete_execution",
    "count_executions_by_org",
    "count_executions_by_plan",
    "count_executions_by_experiment",
    "delete_experiment_executions",
    "update_execution_result",
    "get_executions_summary",
]


async def create_execution(
    db: AsyncSession,
    org_id: UUID4,
    exp_id: UUID4,
    user_id: UUID4,
    exp: schemas.ExecutionCreate,
) -> models.Execution:
    db_exp = models.Execution(
        org_id=org_id,
        experiment_id=exp_id,
        plan_id=str(exp.plan_id) if exp.plan_id else None,
        user_id=str(user_id),
        result=exp.result,
        log=exp.log,
        user_state=schemas.ExecutionPendingState().model_dump(),
    )
    db.add(db_exp)
    await db.commit()

    return db_exp


async def update_execution_result(
    db: AsyncSession,
    org_id: UUID4,
    exp_id: UUID4,
    exec_id: UUID4,
    payload: schemas.ExecutionCreate,
) -> None:
    q = (
        update(models.Execution)
        .where(models.Execution.id == str(exec_id))
        .where(models.Execution.experiment_id == str(exp_id))
        .where(models.Execution.org_id == str(org_id))
        .values(result=payload.result, log=payload.log)
    )

    await db.execute(q)
    await db.commit()


async def count_running_executions_by_org(
    db: AsyncSession, org_id: UUID4
) -> int:
    return (
        await db.execute(
            select(func.count(models.Execution.id))
            .where(models.Execution.org_id == str(org_id))
            .where(models.Execution.user_state["current"].astext == "running")
        )
    ).scalar_one()


async def count_executions_by_org(db: AsyncSession, org_id: UUID4) -> int:
    return (
        await db.execute(
            select(func.count(models.Execution.id)).where(
                models.Execution.org_id == str(org_id)
            )
        )
    ).scalar_one()


async def count_executions_by_experiment(
    db: AsyncSession, exp_id: UUID4
) -> int:
    return (
        await db.execute(
            select(func.count(models.Execution.id)).where(
                models.Execution.experiment_id == str(exp_id)
            )
        )
    ).scalar_one()


async def count_executions_by_plan(db: AsyncSession, plan_id: UUID4) -> int:
    return (
        await db.execute(
            select(func.count(models.Execution.id)).where(
                models.Execution.plan_id == str(plan_id)
            )
        )
    ).scalar_one()


async def get_execution(
    db: AsyncSession, exec_id: UUID4
) -> models.Execution | None:
    return cast(models.Execution, await db.get(models.Execution, str(exec_id)))


async def get_execution_without_log(
    db: AsyncSession, exec_id: UUID4
) -> Row | None:
    results = await db.execute(
        select(
            models.Execution.id,
            models.Execution.created_date,
            models.Execution.org_id,
            models.Execution.experiment_id,
            models.Execution.plan_id,
            models.Execution.user_id,
            models.Execution.user_state,
            models.Execution.result,
        ).where(models.Execution.id == str(exec_id))
    )
    return results.first()


async def get_execution_without_log_nor_journal(
    db: AsyncSession, exec_id: UUID4
) -> Row | None:
    results = await db.execute(
        select(
            models.Execution.id,
            models.Execution.created_date,
            models.Execution.org_id,
            models.Execution.experiment_id,
            models.Execution.plan_id,
            models.Execution.user_id,
            models.Execution.user_state,
        ).where(models.Execution.id == str(exec_id))
    )
    return results.first()


async def get_executions_by_org(
    db: AsyncSession, org_id: UUID4, page: int = 0, limit: int = 10
) -> List[models.Execution]:
    results = await db.execute(
        select(models.Execution)
        .where(models.Execution.org_id == str(org_id))
        .order_by(desc(models.Execution.created_date))
        .offset(page)
        .limit(limit)
    )
    return results.scalars().all()


async def get_executions_by_experiment(
    db: AsyncSession, exp_id: UUID4, page: int = 0, limit: int = 10
) -> List[models.Execution]:
    results = await db.execute(
        select(models.Execution)
        .where(models.Execution.experiment_id == str(exp_id))
        .order_by(desc(models.Execution.created_date))
        .offset(page)
        .limit(limit)
    )
    return results.scalars().all()


async def get_executions_by_plan(
    db: AsyncSession, plan_id: UUID4, page: int = 0, limit: int = 10
) -> List[models.Execution]:
    results = await db.execute(
        select(models.Execution)
        .where(models.Execution.plan_id == str(plan_id))
        .order_by(desc(models.Execution.created_date))
        .offset(page)
        .limit(limit)
    )
    return results.scalars().all()


async def delete_execution(db: AsyncSession, exec_id: UUID4) -> None:
    await db.execute(
        delete(models.Execution).where(models.Execution.id == str(exec_id))
    )
    await db.commit()


async def delete_experiment_executions(db: AsyncSession, exp_id: UUID4) -> None:
    await db.execute(
        delete(models.Execution).where(
            models.Execution.experiment_id == str(exp_id)
        )
    )
    await db.commit()


async def does_execution_belong_to_org(
    db: AsyncSession,
    org_id: UUID4,
    exec_id: UUID4,
) -> bool:
    result = await db.execute(
        select(models.Execution.id)
        .where(models.Execution.id == str(exec_id))
        .where(models.Execution.org_id == str(org_id))
    )
    return result.scalar() is not None


async def is_execution_linked_to_experiment(
    db: AsyncSession,
    exp_id: UUID4,
    exec_id: UUID4,
) -> bool:
    result = await db.execute(
        select(models.Execution.id)
        .where(models.Execution.id == str(exec_id))
        .where(models.Execution.experiment_id == str(exp_id))
    )
    return result.scalar() is not None


async def get_executions_summary(
    db: AsyncSession, org_id: UUID4, exp_id: UUID4
) -> List[Dict[str, Any]]:
    results = await db.execute(
        select(
            DictBundle(
                "x",
                models.Execution.id.label("id"),
                models.Execution.result["deviated"].label("deviated"),
                models.Execution.result["status"].label("status"),
                models.Execution.result["start"].label("start"),
                models.Execution.result["end"].label("end"),
            )
        )
        .where(models.Execution.org_id == str(org_id))
        .where(models.Execution.experiment_id == str(exp_id))
        .order_by(asc(models.Execution.created_date))
    )
    return results.scalars().all()


async def set_user_state(
    db: AsyncSession,
    org_id: UUID4,
    exec_id: UUID4,
    state: Dict[str, Any],
) -> None:
    q = (
        update(models.Execution)
        .where(models.Execution.id == str(exec_id))
        .where(models.Execution.org_id == str(org_id))
        .values(user_state=state)
    )

    await db.execute(q)
    await db.commit()


async def get_user_state(
    db: AsyncSession, org_id: UUID4, exec_id: UUID4
) -> Dict[str, str]:
    q = (
        select(models.Execution.user_state)
        .where(models.Execution.id == str(exec_id))
        .where(models.Execution.org_id == str(org_id))
    )

    result = await db.execute(q)
    return result.scalars().first()  # type: ignore


async def compute_metrics(db: AsyncSession, org_id: UUID4) -> Dict[str, Any]:
    q = (
        select(models.Execution.user_state)
        .where(models.Execution.id == str(exec_id))
        .where(models.Execution.org_id == str(org_id))
    )

    result = await db.execute(q)
    return result.scalars().first()  # type: ignore