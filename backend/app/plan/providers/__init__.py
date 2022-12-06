import logging

from starlette.requests import Request

from app import deployment
from app.database import SessionLocal

from .. import crud, errors, schemas
from . import gcp, github, noop, rbly
from .utils import get_deployment_from_plan

__all__ = ["delete_plan", "schedule_plan"]

logger = logging.getLogger(__name__)


async def schedule_plan(
    plan: schemas.Plan, org_id: str, user_id: str, request: Request
) -> None:
    try:
        dep = await get_deployment_from_plan(plan)
    except deployment.errors.DeploymentNotFoundError:
        async with SessionLocal() as db:
            dep_id = plan.definition.deployment.deployment_id
            await crud.set_status(
                db,
                plan.id,
                schemas.PlanStatus.creation_error,
                error=f"deployment '{dep_id}' not found",
            )
        raise

    # do not schedule from here when the deployment is carried by the agent
    if plan.definition.schedule.via_agent:
        async with SessionLocal() as db:
            await crud.mark_schedulable(
                db, org_id, plan.id, dep.definition.type
            )
        return None

    try:
        match dep.definition.type:
            case "github":
                await github.execute_plan(plan, dep, org_id)
            case "gcp_cloud_run":
                await gcp.cloud_run_job.execute_plan(plan, dep, org_id, request)
            case "reliably_cloud":
                await rbly.execute_plan(plan, dep, org_id, user_id, request)
            case "noop":
                await noop.execute_plan(plan, dep)
    except errors.PlanFailedError as x:
        async with SessionLocal() as db:
            await crud.set_status(
                db, plan.id, schemas.PlanStatus.creation_error, error=x.message
            )
        raise

    async with SessionLocal() as db:
        await crud.set_status(db, plan.id, schemas.PlanStatus.created)


async def delete_plan(plan: schemas.Plan) -> None:
    try:
        dep = await get_deployment_from_plan(plan)
    except deployment.errors.DeploymentNotFoundError:
        dep_id = plan.definition.deployment.deployment_id
        logger.warning(
            f"Plan {plan.id} was referencing deployment {dep_id} "
            f"which does not exist. Some resources may remain undeleted."
        )
        async with SessionLocal() as db:
            await crud.set_status(db, plan.id, schemas.PlanStatus.deleted)
        return None
    except Exception:
        async with SessionLocal() as db:
            dep_id = plan.definition.deployment.deployment_id
            await crud.set_status(
                db,
                plan.id,
                schemas.PlanStatus.deletion_error,
                error=f"failed to fetch deployment '{dep_id}'",
            )
        raise

    if plan.definition.schedule.via_agent:
        async with SessionLocal() as db:
            await crud.set_status(db, plan.id, schemas.PlanStatus.deleted)
        return None

    try:
        match dep.definition.type:
            case "github":
                await github.delete_plan(plan, dep)
            case "gcp_cloud_run":
                await gcp.cloud_run_job.delete_plan(plan, dep)
            case "reliably_cloud":
                await rbly.delete_plan(plan, dep)
            case "noop":
                await noop.delete_plan(plan, dep)
    except errors.PlanFailedError as e:
        async with SessionLocal() as db:
            await crud.set_status(
                db, plan.id, schemas.PlanStatus.deletion_error, error=str(e)
            )
        raise
    except Exception:
        async with SessionLocal() as db:
            dep_id = plan.definition.deployment.deployment_id
            await crud.set_status(
                db,
                plan.id,
                schemas.PlanStatus.deletion_error,
                error=f"failed to delete plan '{plan.id}'",
            )
        raise

    async with SessionLocal() as db:
        await crud.set_status(db, plan.id, schemas.PlanStatus.deleted)
