import logging
import secrets
from typing import cast

import httpx
from starlette.requests import Request

from app import deployment
from app.plan import schemas
from app.plan.errors import PlanFailedError
from app.plan.providers.utils import get_experiment_direct_url

__all__ = ["delete_plan", "execute_plan"]

logger = logging.getLogger(__name__)


async def execute_plan(
    plan: schemas.Plan,
    dep: deployment.schemas.Deployment,
    org_id: str,
    request: Request,
) -> None:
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
        raise PlanFailedError(str(plan.id), "Failed to create Cloud Run Job")


async def delete_plan(
    plan: schemas.Plan, dep: deployment.schemas.Deployment
) -> None:
    logger.info(f"Deleting plan {str(plan.id)} from Reliably")


###############################################################################
# Private functions
###############################################################################
async def create_cloud_run_job(
    plan: schemas.Plan,
    dep: deployment.schemas.DeploymentGCPCloudRunDefinition,
    org_id: str,
    request: Request,
) -> None:
    labels = {"cloud.googleapis.com/location": dep.location}

    experiment_url = get_experiment_direct_url(plan, org_id, request)
    if not dep.access_token:
        raise PlanFailedError(
            str(plan.id),
            "Failed to create GCP Cloud Run job, missing an access token",
        )

    access_token = dep.access_token.get_secret_value()
    base_url = (
        f"https://{dep.location}-run.googleapis.com/apis/run.googleapis.com"
    )

    async with httpx.AsyncClient() as client:
        client.base_url = httpx.URL(base_url)
        client.headers = httpx.Headers(
            {
                "Accept": "application/json; charset=utf-8",
                "Authorization": f"Bearer {access_token}",
            }
        )

        annotations = {
            "client.knative.dev/user-image": dep.image,
            "run.googleapis.com/client-name": "reliably",
            "run.googleapis.com/launch-stage": "BETA",
            "reliably.com/plan": str(plan.id),
        }

        sa_name = dep.service_acount_name
        sa = sa_name.get_secret_value() if sa_name else ""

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
            f"/v1/namespaces/{dep.project_id}/jobs",
            params={"alt": "json"},
            json={
                "apiVersion": "run.googleapis.com/v1",
                "kind": "Job",
                "metadata": {
                    "annotations": annotations,
                    "labels": labels,
                    "name": f"plan-{plan.id}",
                    "namespace": dep.project_id,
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
                                    "serviceAccountName": sa,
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
                "Failed to create GCP Cloud Run job: "
                f"{r.status_code} => {r.json()}",
            )
