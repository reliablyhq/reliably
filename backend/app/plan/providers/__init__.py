from app import deployment
from app.database import SessionLocal

from .. import schemas
from . import github, noop

__all__ = ["schedule_plan"]


async def schedule_plan(plan: schemas.Plan) -> None:
    dep = await get_deployment_from_plan(plan)
    print(dep.definition.type)
    match dep.definition.type:
        case "github":
            await github.execute_plan(plan, dep)
        case "noop":
            await noop.execute_plan(plan, dep)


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
