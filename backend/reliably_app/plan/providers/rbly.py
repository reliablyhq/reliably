import asyncio
import hashlib
import logging
import secrets
from base64 import b64encode
from typing import Any, List, Tuple, cast

import httpx
from starlette.requests import Request

from reliably_app import (
    agent,
    deployment,
    environment,
    integration,
    organization,
    token,
)
from reliably_app.config import get_settings
from reliably_app.database import SessionLocal
from reliably_app.observability import span
from reliably_app.plan import schemas
from reliably_app.plan.errors import PlanFailedError
from reliably_app.plan.providers.utils import get_experiment_direct_url
from reliably_app.task import get_org_id_hash_prefix

__all__ = ["delete_plan", "execute_plan"]

logger = logging.getLogger("reliably_app")
METADATA_BASE = "http://metadata.google.internal/computeMetadata/v1"
METADATA_TOKEN_URL = f"{METADATA_BASE}/instance/service-accounts/default/token"
METADATA_PROJECT_ID_URL = f"{METADATA_BASE}/project/project-id"
METADATA_SA_EMAIL_URL = (
    f"{METADATA_BASE}/instance/service-accounts/default/email"
)


async def execute_plan(
    plan: schemas.Plan,
    dep: deployment.schemas.Deployment,
    env: environment.schemas.Environment | None,
    integrations: List[integration.schemas.IntegrationFull],
    org_id: str,
    user_id: str,
    request: Request | None,
) -> None:
    logger.info(f"Executing plan {str(plan.id)} with Reliably")

    await create_cloud_run_job(
        plan,
        cast(
            deployment.schemas.DeploymentReliablyCloudDefinition,
            dep.definition,
        ),
        env,
        integrations,
        org_id,
        user_id,
        request,
    )


async def delete_plan(
    plan: schemas.Plan,
    dep: deployment.schemas.Deployment,
    env: environment.schemas.Environment | None,
) -> None:
    logger.info(f"Deleting plan {str(plan.id)} from Reliably")

    await delete_cloud_resources(
        plan,
        cast(
            deployment.schemas.DeploymentReliablyCloudDefinition,
            dep.definition,
        ),
        env,
    )


###############################################################################
# Private functions
###############################################################################
async def get_gcp_token(audience: str) -> Tuple[str, str]:
    token = project_id = None

    with span("plan-schedule-get-gcp-info"):
        async with httpx.AsyncClient(http2=True) as client:
            r = await client.get(
                METADATA_TOKEN_URL,
                headers={
                    "Metadata-Flavor": "Google",
                },
            )
            if r.status_code > 399:
                return ("", "")

            token = r.json()["access_token"]

            r = await client.get(
                METADATA_PROJECT_ID_URL,
                headers={
                    "Metadata-Flavor": "Google",
                },
            )
            if r.status_code > 399:
                return (token, "")

            project_id = r.text

        return (token, project_id)


async def create_cloud_run_job(
    plan: schemas.Plan,
    dep: deployment.schemas.DeploymentReliablyCloudDefinition,
    env: environment.schemas.Environment | None,
    integrations: List[integration.schemas.IntegrationFull],
    org_id: str,
    user_id: str,
    request: Request | None,
) -> None:
    settings = get_settings()

    host = settings.RELIABLY_DOMAIN
    if not host.startswith("https://"):
        host = f"https://{host}"

    plan_id = str(plan.id)
    labels = {"cloud.googleapis.com/location": dep.location}
    # sa_email = settings.CLOUDRUN_JOB_SA

    base_url = (
        f"https://{dep.location}-run.googleapis.com/apis/run.googleapis.com"
    )

    if request:
        get_experiment_direct_url(plan, org_id, request)

    tk, project_id = await get_gcp_token(audience=base_url)
    if not tk or not project_id:
        logger.error("failed to lookup credentials or project_id")
        raise PlanFailedError(plan_id, "Internal Plan Error")

    token_secret_name = await store_agent_token_as_secret(
        project_id, org_id, user_id, plan_id, tk
    )

    async with SessionLocal() as db:
        org = await organization.crud.get_org(db, org_id)
        if not org:
            raise PlanFailedError(plan_id, f"organization {org_id} not found")
        sa_email = str(org.service_account)

    logger.debug(
        f"Scheduling Reliably job in project '{project_id}' with '{sa_email}'"
    )

    async with httpx.AsyncClient(http2=True, timeout=60.0) as client:
        client.base_url = httpx.URL(base_url)
        client.headers = httpx.Headers(
            {
                "Accept": "application/json; charset=utf-8",
                "Authorization": f"Bearer {tk}",
            }
        )

        annotations = {
            "client.knative.dev/user-image": dep.image,
            "run.googleapis.com/client-name": "reliably",
            "run.googleapis.com/launch-stage": "BETA",
            "reliably.com/org": str(org_id),
            "reliably.com/plan": plan_id,
        }

        (
            envs,
            volumes,
            volume_mounts,
            control_files,
            var_files,
        ) = build_env_and_volumes(
            org_id, host, token_secret_name, env, integrations
        )

        args = [
            "service",
            "plan",
            "execute",
            "--set-status",
            "--skip-context",
            "--log-stdout",
        ]

        for varfile_path in var_files:
            args.extend(["--var-file", varfile_path])

        for control_path in control_files:
            args.extend(["--control-file", control_path])

        args.append(plan_id)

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
                                    "maxRetries": 0,
                                    "containers": [
                                        {
                                            "image": dep.image,
                                            "volumeMounts": volume_mounts,
                                            "args": args,
                                            "resources": {
                                                "limits": {
                                                    "memory": "512Mi",
                                                    "cpu": "1.0",
                                                }
                                            },
                                            "env": envs,
                                        }
                                    ],
                                    "volumes": volumes,
                                }
                            }
                        },
                    }
                },
            },
        )

        if r.status_code > 399:
            logger.error(
                "Failed to create Reliably cloud job"
                f"{r.status_code} => {r.json()} [PLAN: {str(plan.id)}]",
            )
            raise PlanFailedError(plan_id, "Internal Plan Error")

        logger.info(
            f"Plan {plan_id} created [{plan.definition.schedule.type}]: "
            f"{r.status_code}: {r.json()}"
        )

        if plan.definition.schedule.type != "cron":
            await asyncio.sleep(0.5)

            attributes = {"plan_id": plan_id, "org_id": str(org.id)}
            with span("plan-wait-to-be-ready", attributes=attributes):
                for i in range(10):
                    r = await client.get(
                        f"/v1/namespaces/{project_id}/jobs/{job_name}?alt=json"
                    )

                    if r.status_code > 399:
                        logger.error(
                            "Failed to retrieve Reliably cloud job status: "
                            f"{r.status_code} => {r.json()} "
                            f"[PLAN: {str(plan.id)}]",
                        )
                        raise PlanFailedError(plan_id, "Internal Plan Error")

                    j = r.json()
                    logger.info(
                        f"[Iteration {i}] Status of plan {plan_id}: {j}"
                    )
                    if "conditions" in j["status"]:
                        condition = j["status"]["conditions"][-1]

                        if (
                            condition["type"] == "Ready"
                            and condition["status"] == "True"
                        ):
                            break
                    await asyncio.sleep(0.5)
                else:
                    logger.error(
                        f"Job for plan {plan_id} failed to get ready "
                        f"[PLAN: {str(plan.id)}]",
                    )
                    raise PlanFailedError(plan_id, "Internal Plan Error")

            logger.info(f"Starting plan {plan_id}")

            r = await client.post(
                f"/v1/namespaces/{project_id}/jobs/{job_name}:run"
            )

            if r.status_code > 399:
                logger.error(
                    "Failed to execute Reliably cloud job: "
                    f"{r.status_code} => {r.json()} "
                    f"[PLAN: {str(plan.id)}]",
                )
                raise PlanFailedError(plan_id, "Internal Plan Error")
        else:
            job_id = f"projects/{project_id}/locations/{dep.location}/jobs/{job_name}"  # noqa
            target_url = f"{base_url}/v1/namespaces/{project_id}/jobs/{job_name}:run"  # noqa
            sched_url = f"https://cloudscheduler.googleapis.com/v1/projects/{project_id}/locations/{dep.location}/jobs"  # noqa

            plan_sched = settings.PLAN_SCHEDULER_SA
            pattern = plan.definition.schedule.pattern
            logger.info(f"Scheduling plan {plan_id} with pattern: {pattern}")

            r = await client.post(
                sched_url,
                json={
                    "name": job_id,
                    "description": f"Schedule for plan {plan_id}",
                    "schedule": pattern,
                    "timeZone": "Etc/UTC",
                    "httpTarget": {
                        "uri": target_url,
                        "httpMethod": "POST",
                        "oauthToken": {"serviceAccountEmail": plan_sched},
                    },
                },
            )

            if r.status_code > 399:
                logger.error(
                    "Failed to schedule Reliably job to run periodically: "
                    f"{r.status_code} => {r.text}"
                    f"[PLAN: {str(plan.id)}]",
                )
                raise PlanFailedError(plan_id, "Internal Plan Error")


async def store_agent_token_as_secret(
    project_id: str, org_id: str, user_id: str, plan_id: str, gcp_token: str
) -> str:
    prefix = get_org_id_hash_prefix(str(org_id))

    secret_name = f"{prefix}_RAT_{plan_id}"
    attrs = {"project_id": project_id, "secret_name": secret_name}

    with span("plan-schedule-get-gcp-info", attributes=attrs):
        async with SessionLocal() as db:
            agt = await agent.crud.get_user_internal_agent(
                db, org_id, user_id  # type: ignore
            )
            if not agt:
                logger.error(
                    f"Missing agent for user {user_id} [PLAN: {plan_id}]"
                )
                raise PlanFailedError(plan_id, "Internal Plan Error")

            tc = token.schemas.TokenCreate(name=secret_name)
            agt_token = await token.crud.create_token(
                db, org_id, agt.user_id, tc  # type: ignore
            )

        async with httpx.AsyncClient(http2=True, timeout=60.0) as client:
            client.base_url = httpx.URL("https://secretmanager.googleapis.com")
            client.headers = httpx.Headers(
                {
                    "Accept": "application/json; charset=utf-8",
                    "Authorization": f"Bearer {gcp_token}",
                }
            )

            r = await client.post(
                f"/v1/projects/{project_id}/secrets",
                params={"secretId": secret_name},
                json={"replication": {"automatic": {}}},
            )
            if r.status_code > 399:
                logger.error(
                    "Failed to create secret for Reliably cloud job's token: "
                    f"{r.status_code} => {r.json()} "
                    f"[PLAN: {plan_id}]"
                )
                raise PlanFailedError(plan_id, "Internal Plan Error")

            token_payload = b64encode(cast(bytes, agt_token.token))

            r = await client.post(
                f"/v1/projects/{project_id}/secrets/{secret_name}:addVersion",
                json={"payload": {"data": token_payload.decode("utf-8")}},
            )
            if r.status_code > 399:
                logger.error(
                    "Failed to add secret version for Reliably job's token: "
                    f"{r.status_code} => {r.json()} "
                    f"[PLAN: {plan_id}]"
                )
                raise PlanFailedError(plan_id, "Internal Plan Error")

        return secret_name


async def delete_cloud_resources(
    plan: schemas.Plan,
    dep: deployment.schemas.DeploymentReliablyCloudDefinition,
    env: environment.schemas.Environment | None,
) -> None:
    plan_id = str(plan.id)
    job_name = f"plan-{plan_id}"

    secret_name = None
    if env:
        prefix = get_org_id_hash_prefix(str(env.org_id))
        secret_name = f"{prefix}_RAT_{plan_id}"

    base_url = (
        f"https://{dep.location}-run.googleapis.com/apis/run.googleapis.com"
    )

    attrs = {
        "plan_id": plan_id,
        "secret_name": secret_name or "",
        "job_name": job_name,
    }

    with span("plan-schedule-get-gcp-info", attributes=attrs):
        tk, project_id = await get_gcp_token(audience=base_url)
        if not tk or not project_id:
            logger.error(
                f"failed to lookup credentials or project_id [PLAN: {plan.id}]"
            )
            raise PlanFailedError(plan_id, "Internal Plan Error")

        async with httpx.AsyncClient(http2=True, timeout=60.0) as client:
            client.base_url = httpx.URL(base_url)
            client.headers = httpx.Headers(
                {
                    "Accept": "application/json; charset=utf-8",
                    "Authorization": f"Bearer {tk}",
                }
            )

            if plan.definition.schedule.type == "cron":
                sched_url = f"https://cloudscheduler.googleapis.com/v1/projects/{project_id}/locations/{dep.location}/jobs/{job_name}"  # noqa
                r = await client.delete(sched_url)
                if r.status_code > 399 and r.status_code != 404:
                    logger.error(
                        "Failed to delete Reliably scheduler job"
                        f"{r.status_code} => {r.text}"
                        f" [PLAN: {plan.id}]"
                    )
                    raise PlanFailedError(plan_id, "Internal Plan Error")

            r = await client.delete(
                f"/v1/namespaces/{project_id}/jobs/{job_name}"
            )
            if r.status_code > 399 and r.status_code != 404:
                logger.error(
                    "Failed to delete Reliably job"
                    f"{r.status_code} => {r.text} "
                    f"[PLAN: {plan.id}]"
                )
                raise PlanFailedError(plan_id, "Internal Plan Error")

            if secret_name:
                secret_url = f"https://secretmanager.googleapis.com/v1/projects/{project_id}/secrets/{secret_name}"  # noqa
                r = await client.delete(secret_url)
                if r.status_code > 399 and r.status_code != 404:
                    logger.error(
                        "Failed to delete secret for Reliably job's token: "
                        f"{r.status_code} => {r.json()}",
                    )
                    raise PlanFailedError(plan_id, "Internal Plan Error")


def build_env_and_volumes(
    org_id: str,
    host: str,
    token_secret_name: str,
    env: environment.schemas.Environment | None,
    integrations: List[integration.schemas.IntegrationFull],
) -> Tuple[List, List, List, List[str], List[str]]:
    volumes = []
    volume_mounts = []
    envs: List[Any] = []
    var_files: List[str] = []
    control_files: List[str] = []

    prefix = get_org_id_hash_prefix(str(org_id))

    if env:
        env_id = str(env.id)

        for sec in env.secrets.__root__:
            k = hashlib.sha256(
                f"{env_id}-{sec.key}".encode("utf-8")
            ).hexdigest()
            secret_name = f"{prefix}_SEC-{k}"

            if isinstance(sec, environment.schemas.EnvironmentSecretAsFile):
                volume_name = secrets.token_hex(8)
                volumes.append(
                    {
                        "name": volume_name,
                        "secret": {
                            "items": [{"key": "latest", "path": sec.file}],
                            "secretName": secret_name,
                        },
                    }
                )
                volume_mounts.append(
                    {
                        "mountPath": sec.mount,
                        "name": volume_name,
                    }
                )
            else:
                envs.append(
                    {
                        "name": sec.var_name,
                        "valueFrom": {  # type: ignore
                            "secretKeyRef": {
                                "key": "latest",
                                "name": secret_name,
                            }
                        },
                    }
                )

        for envvar in env.envvars.__root__:
            envs.append({"name": envvar.var_name, "value": envvar.value})

    for intg in integrations:
        int_id = str(intg.id)
        intg_env = intg.environment

        if not intg_env:
            continue

        for envvar in intg_env.envvars.__root__:
            envs.append({"name": envvar.var_name, "value": envvar.value})

        volume_name = f"ctrl_file_{int_id}"
        control_files.append(
            f"/home/svc/.chaostoolkit/controls/{int_id}/controls.json"
        )
        volumes.append(
            {
                "name": volume_name,
                "secret": {
                    "items": [{"key": "latest", "path": "controls.json"}],
                    "secretName": f"{prefix}_INT-{int_id}-control",
                },
            }
        )
        volume_mounts.append(
            {
                "mountPath": f"/home/svc/.chaostoolkit/controls/{int_id}",
                "name": volume_name,
            }
        )
        volume_name = f"var_file_{int_id}"
        var_files.append(f"/home/svc/.chaostoolkit/vars/{int_id}/varfile.json")
        volumes.append(
            {
                "name": volume_name,
                "secret": {
                    "items": [{"key": "latest", "path": "varfile.json"}],
                    "secretName": f"{prefix}_INT-{int_id}-varfile",
                },
            }
        )
        volume_mounts.append(
            {
                "mountPath": f"/home/svc/.chaostoolkit/vars/{int_id}",
                "name": volume_name,
            }
        )

        for sec in intg_env.secrets.__root__:
            k = hashlib.sha256(
                f"{int_id}-{sec.key}".encode("utf-8")
            ).hexdigest()
            secret_name = f"{prefix}_SEC-INT-{k}"

            if isinstance(sec, environment.schemas.EnvironmentSecretAsFile):
                volume_name = secrets.token_hex(8)
                volumes.append(
                    {
                        "name": volume_name,
                        "secret": {
                            "items": [{"key": "latest", "path": sec.file}],
                            "secretName": secret_name,
                        },
                    }
                )
                volume_mounts.append(
                    {
                        "mountPath": sec.mount,
                        "name": volume_name,
                    }
                )
            elif isinstance(sec, environment.schemas.EnvironmentSecret):
                envs.append(
                    {
                        "name": sec.var_name,
                        "valueFrom": {  # type: ignore
                            "secretKeyRef": {
                                "key": "latest",
                                "name": secret_name,
                            }
                        },
                    }
                )

    envs.append({"name": "RELIABLY_SERVICE_HOST", "value": host})
    envs.append({"name": "RELIABLY_ORGANIZATION_ID", "value": org_id})

    envs.append(
        {
            "name": "RELIABLY_SERVICE_TOKEN",
            "valueFrom": {  # type: ignore
                "secretKeyRef": {"key": "latest", "name": token_secret_name}
            },
        }
    )

    return (envs, volumes, volume_mounts, control_files, var_files)
