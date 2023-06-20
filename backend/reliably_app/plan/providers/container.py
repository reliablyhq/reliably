import asyncio
import logging
from typing import Dict, List, cast

import docker
from docker.errors import NotFound

from reliably_app import agent, deployment, environment, integration, job, token
from reliably_app.config import get_settings
from reliably_app.database import SessionLocal
from reliably_app.plan import schemas
from reliably_app.plan.errors import PlanFailedError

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
        async with SessionLocal() as db:
            j = await job.crud.get_job_by_type(
                db, org_id, "plan", "plan_id", str(plan.id)
            )
            if not j:
                await job.crud.enqueue_job(
                    org_id,
                    job.schemas.JobCreate(
                        user_id=user_id,
                        pattern=plan.definition.schedule.pattern,
                        definition=job.schemas.JobPlan(
                            type="plan",
                            plan_id=plan.id,
                        ),
                    ),
                )
                return None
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

    token = await create_agent_token(str(plan.id), org_id, user_id)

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
        token,
    )


async def delete_plan(
    plan: schemas.Plan,
    dep: deployment.schemas.Deployment,
    env: environment.schemas.Environment | None,
) -> None:
    logger.info(f"Deleting plan {str(plan.id)} from local system")

    if plan.definition.schedule.type == "cron":
        async with SessionLocal() as db:
            j = await job.crud.get_job_by_type(
                db, plan.org_id, "plan", "plan_id", str(plan.id)
            )
            if j:
                await job.crud.remove_job(db, plan.org_id, str(j.id))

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
    token: str,
) -> None:
    settings = get_settings()

    name = str(plan.id)
    logger.info(f"Trying to create Docker container with name '{name}'")

    v = {}
    if dep.volumes:
        v = {k: v.dict() for k, v in dep.volumes.items()}

    command = [
        "service",
        "plan",
        "execute",
        "--set-status",
        "--log-stdout",
        "--load-environment",
        str(plan.id),
    ]

    if settings.CLI_RELIABLY_SERVICE_HOST:
        service_host = settings.CLI_RELIABLY_SERVICE_HOST
    else:
        service_host = f"https://{settings.RELIABLY_DOMAIN}"

    if settings.CLI_RELIABLY_HOST:
        host = settings.CLI_RELIABLY_HOST
    else:
        host = settings.RELIABLY_DOMAIN

    use_http = "false" if service_host.startswith("https://") else "true"
    verify_tls = "false" if use_http else "true"

    if settings.CLI_RELIABLY_VERIFY_TLS is not None:
        verify_tls = "true" if settings.CLI_RELIABLY_VERIFY_TLS else "false"

    variables: Dict[str, str] = {
        "RELIABLY_SERVICE_TOKEN": token,
        "RELIABLY_SERVICE_HOST": service_host,
        "RELIABLY_DOMAIN": settings.RELIABLY_DOMAIN,
        "RELIABLY_HOST": host,
        "RELIABLY_VERIFY_TLS": verify_tls,
        "RELIABLY_USE_HTTP": use_http,
        "RELIABLY_ORGANIZATION_ID": org_id,
        "RELIABLY_USER_ID": user_id,
        "RELIABLY_PLAN_ID": str(plan.id),
    }

    client = docker.from_env()
    try:
        c = client.containers.run(
            dep.image,
            name=name,
            command=command,
            detach=True,
            volumes=v,
            environment=variables,
            working_dir=dep.working_dir,
        )
    except Exception:
        logger.error("Failed to launch Docker container", exc_info=True)
        raise PlanFailedError(str(plan.id), "Internal Plan Error")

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


async def create_agent_token(plan_id: str, org_id: str, user_id: str) -> str:
    secret_name = f"SECRET_{plan_id}"

    async with SessionLocal() as db:
        agt = await agent.crud.get_user_internal_agent(
            db, org_id, user_id  # type: ignore
        )
        if not agt:
            raise PlanFailedError(
                plan_id, "failed to lookup internal agent to run plan"
            )

        agt_token = await token.crud.get_by_token_name(db, secret_name)
        if not agt_token:
            tc = token.schemas.TokenCreate(name=secret_name)
            agt_token = await token.crud.create_token(
                db, org_id, agt.user_id, tc  # type: ignore
            )

        return agt_token.token.decode("utf-8")
