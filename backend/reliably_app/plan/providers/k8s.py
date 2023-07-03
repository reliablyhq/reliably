import asyncio
import logging
from typing import Any, Dict, List, cast

try:
    from kubernetes import client, config, utils

    HAS_KUBERNETES = True
except ImportError:
    HAS_KUBERNETES = False

from reliably_app import agent, deployment, environment, integration, token
from reliably_app.__version__ import __version__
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
    if not HAS_KUBERNETES:
        raise PlanFailedError(str(plan.id), "missing Kubernetes dependencies")

    logger.info(f"Executing plan {str(plan.id)} locally")

    tk = await create_agent_token(str(plan.id), org_id, user_id)

    pattern: str | None = None
    if plan.definition.schedule.type == "cron":
        pattern = plan.definition.schedule.pattern

    d = cast(
        deployment.schemas.DeploymentKubernetesJobDefinition, dep.definition
    )

    await asyncio.to_thread(
        apply_job, d.manifest, tk, org_id, user_id, str(plan.id), pattern
    )


async def delete_plan(
    plan: schemas.Plan,
    dep: deployment.schemas.Deployment,
    env: environment.schemas.Environment | None,
) -> None:
    if not HAS_KUBERNETES:
        raise PlanFailedError(str(plan.id), "missing Kubernetes dependencies")

    plan_id = str(plan.id)
    logger.info(f"Deleting plan {plan_id} from local system")

    d = cast(
        deployment.schemas.DeploymentKubernetesJobDefinition, dep.definition
    )

    await asyncio.to_thread(delete_job, d.manifest, plan_id)


###############################################################################
# Private functions
###############################################################################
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


def apply_job(
    manifest: List[Dict[str, Any]],
    tk: str,
    org_id: str,
    user_id: str,
    plan_id: str,
    pattern: str | None,
) -> None:
    cronjob = get_job(manifest)
    if not cronjob:
        raise PlanFailedError(plan_id, "missing Job definition in manifest")

    config.load_incluster_config()
    v1 = client.BatchV1Api()

    add_context(manifest, tk, org_id, user_id, plan_id)
    add_labels(manifest, plan_id)

    if pattern:
        set_schedule(cronjob, pattern)

    utils.create_from_yaml(v1, yaml_obects=manifest)


def delete_job(manifest: List[Dict[str, Any]], plan_id: str) -> None:
    cronjob = get_job(manifest)
    if not cronjob:
        return None

    config.load_incluster_config()
    v1 = client.BatchV1Api()

    ns = get_job_namespace(cronjob)

    v1.delete_namespaced_job(
        name=f"plan-{plan_id}",
        namespace=ns,
        body=client.V1DeleteOptions(
            propagation_policy="Foreground", grace_period_seconds=5
        ),
    )


def get_job_namespace(cronjob: Dict[str, Any]) -> str:
    return cronjob.get("metadata", {}).get("namespace", "default")


def get_job(manifest: List[Dict[str, Any]]) -> Dict[str, Any] | None:
    for o in manifest:
        if (o["apiVersion"] == "batch/v1") and (o["kind"] == "CronJob"):
            return o

    return None


def add_labels(manifest: List[Dict[str, Any]], plan_id: str) -> None:
    for o in manifest:
        md = o.setdefault("metadata", {})
        md["name"] = f"plan-{plan_id}"

        labels = md.setdefault("labels", {})
        labels["reliably.com/plan"] = plan_id

        labels["app.kubernetes.io/managed-by"] = "reliably"
        labels["app.kubernetes.io/component"] = "experiment"
        labels["app.kubernetes.io/version"] = __version__
        labels["app.kubernetes.io/name"] = f"plan-{plan_id}"


def set_schedule(cronjob: Dict[str, Any], pattern: str | None) -> None:
    cronjob["spec"]["schedule"] = pattern


def add_context(
    manifest: List[Dict[str, Any]],
    tk: str,
    org_id: str,
    user_id: str,
    plan_id: str,
) -> None:
    settings = get_settings()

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
        "RELIABLY_SERVICE_TOKEN": tk,
        "RELIABLY_SERVICE_HOST": service_host,
        "RELIABLY_DOMAIN": settings.RELIABLY_DOMAIN,
        "RELIABLY_HOST": host,
        "RELIABLY_VERIFY_TLS": verify_tls,
        "RELIABLY_USE_HTTP": use_http,
        "RELIABLY_ORGANIZATION_ID": org_id,
        "RELIABLY_USER_ID": user_id,
        "RELIABLY_PLAN_ID": plan_id,
    }

    content = ""
    for k, v in variables.items():
        content = f"{content}{k}={v}\n"

    reliably_env = {
        "apiVersion": "v1",
        "kind": "Secret",
        "metadata": {
            "name": "reliably-env",
        },
        "data": {"reliably": content},
    }
    manifest.insert(0, reliably_env)

    cronjob = get_job(manifest)
    tpl = cronjob["spec"]["jobTemplate"]  # type: ignore
    ct = tpl["spec"]["template"]["spec"]["containers"][0]

    mounts = ct.setdefault("envFrom", [])
    mounts.append({"secretRef": "reliably-env", "name": "reliably"})
