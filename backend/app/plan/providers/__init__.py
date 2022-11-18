from starlette.requests import Request

from app import deployment
from app.database import SessionLocal

from .. import crud, errors, schemas
from . import gcp, github, noop

__all__ = ["schedule_plan"]


async def schedule_plan(
    plan: schemas.Plan, org_id: str, request: Request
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
                await github.execute_plan(plan, dep)
            case "gcp_cloud_run":
                await gcp.cloud_run_job.execute_plan(plan, dep, org_id, request)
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


###############################################################################
# Private functions
###############################################################################
async def get_deployment_from_plan(
    plan: schemas.Plan,
) -> deployment.schemas.Deployment:  # noqa
    async with SessionLocal() as db:
        dep = await deployment.crud.get_deployment(
            db, plan.definition.deployment.deployment_id
        )
        if not dep:  # noqa
            raise deployment.errors.DeploymentNotFoundError()

        return deployment.schemas.Deployment.from_orm(dep)
