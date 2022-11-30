import logging
import secrets
from typing import Tuple, cast

import httpx
from starlette.requests import Request

from app import deployment
from app.config import get_settings
from app.plan import schemas
from app.plan.errors import PlanFailedError
from app.plan.providers.utils import get_experiment_direct_url

__all__ = ["execute_plan"]

logger = logging.getLogger(__name__)
METADATA_BASE = "http://metadata.google.internal/computeMetadata/v1"
METADATA_TOKEN_URL = f"{METADATA_BASE}/instance/service-accounts/default/token"
METADATA_PROJECT_ID_URL = f"{METADATA_BASE}/project/project-id"
METADATA_SA_EMAIL_URL = (
    f"{METADATA_BASE}/instance/service-accounts/default/email"
)


async def execute_plan(
    plan: schemas.Plan,
    dep: deployment.schemas.Deployment,
    org_id: str,
    request: Request,
) -> None:
    logger.info(f"Executing plan {str(plan.id)} with Reliably")

    try:
        await create_cloud_run_job(
            plan,
            cast(
                deployment.schemas.DeploymentGCPCloudRunDefinition,
                dep.definition,
            ),
            org_id,
            request,
        )
    except PlanFailedError:
        raise
    except Exception:
        raise PlanFailedError(str(plan.id), "Failed to create the Reliably Job")


###############################################################################
# Private functions
###############################################################################
async def get_gcp_token(audience: str) -> Tuple[str, str, str]:
    token = project_id = email = None

    async with httpx.AsyncClient() as client:
        r = await client.get(
            METADATA_TOKEN_URL,
            headers={
                "Metadata-Flavor": "Google",
            },
        )
        if r.status_code > 399:
            raise RuntimeError("failed to load id token from service")

        token = r.json()["access_token"]

        r = await client.get(
            METADATA_PROJECT_ID_URL,
            headers={
                "Metadata-Flavor": "Google",
            },
        )
        if r.status_code > 399:
            raise RuntimeError("failed to load project id from service")

        project_id = r.text

        r = await client.get(
            METADATA_SA_EMAIL_URL,
            headers={
                "Metadata-Flavor": "Google",
            },
        )
        if r.status_code > 399:
            raise RuntimeError("failed to load SA email from service")

        email = r.text

    return (token, project_id, email)


async def create_cloud_run_job(
    plan: schemas.Plan,
    dep: deployment.schemas.DeploymentGCPCloudRunDefinition,
    org_id: str,
    request: Request,
) -> None:
    settings = get_settings()

    plan_id = str(plan.id)
    labels = {"cloud.googleapis.com/location": dep.location}
    sa_email = settings.CLOUDRUN_JOB_SA

    base_url = (
        f"https://{dep.location}-run.googleapis.com/apis/run.googleapis.com"
    )

    experiment_url = get_experiment_direct_url(plan, org_id, request)

    token, project_id, email = await get_gcp_token(audience=base_url)
    if not token or not project_id:
        raise PlanFailedError(
            plan_id, "failed to lookup credentials or project_id"
        )

    logger.debug(f"Scheduling internally {experiment_url}")
    logger.info(f"SA email: {sa_email}")
    logger.info(f"Scheduling Reliably job in project {project_id}")

    async with httpx.AsyncClient(http2=True, timeout=60.0) as client:
        client.base_url = httpx.URL(base_url)
        client.headers = httpx.Headers(
            {
                "Accept": "application/json; charset=utf-8",
                "Authorization": f"Bearer {token}",
            }
        )

        annotations = {
            "client.knative.dev/user-image": dep.image,
            "run.googleapis.com/client-name": "reliably",
            "run.googleapis.com/launch-stage": "BETA",
            "reliably.com/plan": plan_id,
        }

        envs = []
        if dep.env_vars:
            envs = dep.env_vars[:]
            for e in envs:
                if e["name"] == "RELIABLY_EXPERIMENT_URL":
                    envs.remove(e)
                    break

        if dep.secret_names:
            for k in dep.secret_names:
                envs.append(
                    {
                        "name": k.env,
                        "valueFrom": {  # type: ignore
                            "secretKeyRef": {"key": k.version, "name": k.name}
                        },
                    }
                )

        job_name = f"plan-{plan_id}"
        r = await client.post(
            f"/v1/namespaces/{project_id}/jobs",
            params={"alt": "json"},
            json={
                "apiVersion": "run.googleapis.com/v1",
                "kind": "Job",
                "metadata": {
                    "annotations": annotations,
                    "labels": labels,
                    "name": job_name,
                    "namespace": project_id,
                },
                "spec": {
                    "template": {
                        "metadata": {
                            "annotations": annotations,
                            "labels": {
                                "client.knative.dev/nonce": secrets.token_hex(8)
                            },
                        },
                        "spec": {
                            "template": {
                                "spec": {
                                    "serviceAccountName": sa_email,
                                    "maxRetries": 1,
                                    "containers": [
                                        {
                                            "image": dep.image,
                                            "args": [
                                                "run",
                                                "--rollback-strategy",
                                                "always",
                                                experiment_url,
                                            ],
                                            "resources": {
                                                "limits": {
                                                    "memory": "512Mi",
                                                    "cpu": "1.0",
                                                }
                                            },
                                            "env": envs,
                                        }
                                    ],
                                }
                            }
                        },
                    }
                },
            },
        )

        if r.status_code > 399:
            raise PlanFailedError(
                str(plan.id),
                "Failed to create Reliably cloud job"
                f"{r.status_code} => {r.json()}",
            )

        logger.info(f"Plan {plan_id} scheduled: {r.status_code}: {r.json()}")

        if plan.definition.schedule.type != "cron":
            logger.info(f"Starting plan {plan_id}")

            r = await client.post(
                f"/v1/namespaces/{project_id}/jobs/{job_name}:run"
            )

            if r.status_code > 399:
                raise PlanFailedError(
                    str(plan.id),
                    "Failed to execute Reliably cloud job: "
                    f"{r.status_code} => {r.json()}",
                )
