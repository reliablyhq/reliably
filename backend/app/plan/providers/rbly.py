import asyncio
import logging
import secrets
from typing import Tuple, cast

import google.auth
from   google.auth.transport.requests import AuthorizedSession, Request
from   google.oauth2.id_token import fetch_id_token
import requests
import httpx
from starlette.requests import Request

from app import deployment
from app.plan import schemas
from app.plan.errors import PlanFailedError
from app.plan.providers.utils import get_experiment_direct_url

__all__ = ["execute_plan"]

logger = logging.getLogger(__name__)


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
async def get_gcp_token(plan_id: str) -> Tuple[str, str]:
    credentials, project_id = await asyncio.to_thread(google.auth.default)

    if not credentials:
        raise PlanFailedError(plan_id, "GCP credentials not found")

    if credentials.expired:
        raise PlanFailedError(plan_id, "GCP credentials token expired")

    token = credentials.token
    if not token:
        raise PlanFailedError(plan_id, "GCP credentials missing a token")

    return (credentials.token, project_id)


async def create_cloud_run_job(
    plan: schemas.Plan,
    dep: deployment.schemas.DeploymentGCPCloudRunDefinition,
    org_id: str,
    request: Request,
) -> None:
    plan_id = str(plan.id)
    labels = {"cloud.googleapis.com/location": dep.location}

    base_url = (
        f"https://{dep.location}-run.googleapis.com/apis/run.googleapis.com"
    )

    experiment_url = get_experiment_direct_url(plan, org_id, request)

    token, project_id = await get_gcp_token(plan_id)

    logger.info(f"Scheduling Reliably job in project {project_id}")
    async with httpx.AsyncClient() as client:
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

        r = await client.post(
            f"/v1/namespaces/{project_id}/jobs",
            params={"alt": "json"},
            json={
                "apiVersion": "run.googleapis.com/v1",
                "kind": "Job",
                "metadata": {
                    "annotations": annotations,
                    "labels": labels,
                    "name": f"plan-{plan_id}",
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
                "Failed to create Reliably cloud job: "
                f"{r.status_code} => {r.json()}",
            )
        else:
            logger.info(
                f"Plan {plan_id} scheduled: {r.status_code}: {r.json()}"
            )
