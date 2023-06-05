import asyncio
import logging
from typing import List, cast

import docker
from docker.errors import NotFound

from reliably_app import deployment, environment, integration
from reliably_app.plan import schemas
from reliably_app.plan.tasks import periodic

__all__ = ["delete_plan", "execute_plan"]

logger = logging.getLogger("reliably_app")


async def execute_plan(
    plan: schemas.Plan,
    dep: deployment.schemas.Deployment,
    env: environment.schemas.Environment | None,
    integrations: List[integration.schemas.IntegrationFull],
    org_id: str,
    user_id: str,
) -> None:
    logger.info(f"Executing plan {str(plan.id)} locally")

    if plan.definition.schedule.type == "cron":
        await periodic.schedule_recurring_plan(
            plan,
            dep,
            env,
            integrations,
            org_id,
            user_id,
        )
    else:
        await asyncio.to_thread(
            run_container,
            plan,
            cast(
                deployment.schemas.DeploymentContainerDefinition,
                dep.definition,
            ),
            env,
            integrations,
            org_id,
            user_id,
        )


async def delete_plan(
    plan: schemas.Plan,
    dep: deployment.schemas.Deployment,
    env: environment.schemas.Environment | None,
) -> None:
    logger.info(f"Deleting plan {str(plan.id)} from local system")

    if plan.definition.schedule.type == "cron":
        await periodic.remove_recurring_plan(plan)
    else:
        await asyncio.to_thread(
            stop_and_remove_container,
            plan,
            cast(
                deployment.schemas.DeploymentContainerDefinition,
                dep.definition,
            ),
            env,
        )


###############################################################################
# Private functions
###############################################################################
def run_container(
    plan: schemas.Plan,
    dep: deployment.schemas.DeploymentContainerDefinition,
    env: environment.schemas.Environment | None,
    integrations: List[integration.schemas.IntegrationFull],
    org_id: str,
    user_id: str,
) -> None:
    name = str(plan.id)
    logger.info(f"Trying to create Docker container with name '{name}'")

    v = {}
    if dep.volumes:
        v = {k: v.dict() for k, v in dep.volumes.items()}

    client = docker.from_env()
    c = client.containers.run(
        dep.image,
        name=name,
        detach=True,
        volumes=v,
        working_dir=dep.working_dir,
    )
    logger.info(f"Created Docker container [ID: {c.id}]")


def stop_and_remove_container(
    plan: schemas.Plan,
    dep: deployment.schemas.DeploymentContainerDefinition,
    env: environment.schemas.Environment | None,
) -> None:
    name = str(plan.id)
    logger.info(f"Trying to remove Docker container named '{name}'")

    client = docker.from_env()
    try:
        c = client.containers.get(name)
    except NotFound:
        return None

    # logs = c.logs()
    # logger.info(f"Container [ID: {c.id}] logs: {logs}")

    c.remove(force=True)

    logger.info(f"Removed Docker container [ID: {c.id}]")
