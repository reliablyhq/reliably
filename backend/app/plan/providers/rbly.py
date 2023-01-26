import asyncio
import hashlib
import logging
import secrets
from base64 import b64encode
from typing import Any, List, Literal, Tuple, cast

import httpx
from starlette.requests import Request

from app import agent, deployment, environment, integration, token
from app.config import get_settings
from app.database import SessionLocal
from app.plan import schemas
from app.plan.errors import PlanFailedError
from app.plan.providers.utils import (
    create_var_file_from_integrations,
    get_experiment_direct_url,
    get_integrations_as_a_settings_representation,
)

__all__ = ["delete_plan", "execute_plan"]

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
    env: environment.schemas.Environment | None,
    integrations: List[integration.schemas.IntegrationFull],
    org_id: str,
    user_id: str,
    request: Request,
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

    return (token, project_id)


async def create_cloud_run_job(
    plan: schemas.Plan,
    dep: deployment.schemas.DeploymentReliablyCloudDefinition,
    env: environment.schemas.Environment | None,
    integrations: List[integration.schemas.IntegrationFull],
    org_id: str,
    user_id: str,
    request: Request,
) -> None:
    settings = get_settings()

    host = settings.HOSTNAME
    if host.startswith("https://"):
        host = host.replace("https://", "")

    plan_id = str(plan.id)
    labels = {"cloud.googleapis.com/location": dep.location}
    sa_email = settings.CLOUDRUN_JOB_SA

    base_url = (
        f"https://{dep.location}-run.googleapis.com/apis/run.googleapis.com"
    )

    experiment_url = get_experiment_direct_url(plan, org_id, request)

    tk, project_id = await get_gcp_token(audience=base_url)
    if not tk or not project_id:
        raise PlanFailedError(
            plan_id, "failed to lookup credentials or project_id"
        )

    secret_name = await store_agent_token_as_secret(
        project_id, org_id, user_id, plan_id, tk
    )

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

        volumes = []
        volume_mounts = []
        envs: List[Any] = []

        addon_vars: List[Any] = []
        sec_names = []
        varfile_sec = None
        varfile_path = "/home/svc/.chaostoolkit/varfile.json"
        settings_sec = None
        settings_path = "/home/svc/.chaostoolkit/settings.yaml"

        if integrations:
            settings_sec = await store_settings(
                project_id, plan_id, integrations, tk
            )
            if settings_sec:
                volumes.append(
                    {
                        "name": "settings",
                        "secret": {
                            "items": [
                                {"key": "latest", "path": "settings.yaml"}
                            ],
                            "secretName": settings_sec,
                        },
                    }
                )
                volume_mounts.append(
                    {"mountPath": "/home/svc/.chaostoolkit", "name": "settings"}
                )

            varfile_sec = await store_var_file(
                project_id, plan_id, integrations, tk
            )
            if varfile_sec:
                volumes.append(
                    {
                        "name": "varfile",
                        "secret": {
                            "items": [
                                {"key": "latest", "path": "varfile.json"}
                            ],
                            "secretName": varfile_sec,
                        },
                    }
                )
                volume_mounts.append(
                    {"mountPath": "/home/svc/.chaostoolkit", "name": "varfile"}
                )

            for i in integrations:
                if i.environment.envvars:
                    addon_vars.extend(i.environment.envvars.__root__)

                if i.environment.secrets:
                    sec_names.extend(
                        await store_secrets(
                            project_id, plan_id, i.environment, tk
                        )
                    )

        if env:
            if env.envvars:
                addon_vars.extend(env.envvars.__root__)

            if env.secrets:
                sec_names.extend(
                    await store_secrets(project_id, plan_id, env, tk)
                )

        for e in addon_vars:
            envs.append({"name": e.var_name, "value": e.value})

        for (
            as_file,
            env_name,
            sec_path,
            filepath,
            mountpath,
            volume_name,
        ) in sec_names:
            if as_file:
                volumes.append(
                    {
                        "name": volume_name,  # type: ignore
                        "secret": {
                            "items": [{"key": "latest", "path": filepath}],
                            "secretName": sec_path,
                        },
                    }
                )
                volume_mounts.append(
                    {
                        "mountPath": mountpath,  # type: ignore
                        "name": volume_name,  # type: ignore
                    }
                )
            else:
                envs.append(
                    {
                        "name": env_name,
                        "valueFrom": {  # type: ignore
                            "secretKeyRef": {
                                "key": "latest",
                                "name": sec_path,
                            }
                        },
                    }
                )

        envs.append({"name": "RELIABLY_PLAN_ID", "value": plan_id})
        envs.append({"name": "RELIABLY_HOST", "value": host})

        envs.append(
            {
                "name": "CHAOSTOOLKIT_LOADER_AUTH_BEARER_TOKEN",
                "valueFrom": {  # type: ignore
                    "secretKeyRef": {"key": "latest", "name": secret_name}
                },
            }
        )

        envs.append(
            {
                "name": "RELIABLY_TOKEN",
                "valueFrom": {  # type: ignore
                    "secretKeyRef": {"key": "latest", "name": secret_name}
                },
            }
        )

        envs.append(
            {
                "name": "RELIABLY_OTEL_EXPORTER_OTLP_ENDPOINT",
                "valueFrom": {  # type: ignore
                    "secretKeyRef": {"key": "latest", "name": "otel_endpoint"}
                },
            }
        )

        envs.append(
            {
                "name": "RELIABLY_OTEL_EXPORTER_OTLP_HEADERS",
                "valueFrom": {  # type: ignore
                    "secretKeyRef": {"key": "latest", "name": "otel_api_key"}
                },
            }
        )

        args = [
            "--no-version-check",
            "--verbose",
            "--settings",
            settings_path,
            "run",
            "--rollback-strategy",
            "always",
        ]

        if varfile_sec:
            args.extend(["--var-file", varfile_path])

        args.append(experiment_url)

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
            raise PlanFailedError(
                str(plan.id),
                "Failed to create Reliably cloud job"
                f"{r.status_code} => {r.json()}",
            )

        logger.info(
            f"Plan {plan_id} created [{plan.definition.schedule.type}]: "
            f"{r.status_code}: {r.json()}"
        )

        if plan.definition.schedule.type != "cron":
            await asyncio.sleep(0.5)

            for _ in range(10):
                r = await client.get(
                    f"/v1/namespaces/{project_id}/jobs/{job_name}?alt=json"
                )

                if r.status_code > 399:
                    raise PlanFailedError(
                        str(plan.id),
                        "Failed to retrieve Reliably cloud job status: "
                        f"{r.status_code} => {r.json()}",
                    )

                j = r.json()
                if "conditions" in j["status"]:
                    condition = j["status"]["conditions"][-1]
                    if (
                        condition["type"] == "Ready"
                        and condition["status"] == "True"
                    ):
                        break

                await asyncio.sleep(0.5)
            else:
                raise PlanFailedError(
                    str(plan.id),
                    f"Job for plan {plan_id} failed to get ready",
                )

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
                raise PlanFailedError(
                    str(plan.id),
                    "Failed to schedule Reliably job to run periodically: "
                    f"{r.status_code} => {r.text}",
                )


async def store_secrets(
    project_id: str,
    plan_id: str,
    env: environment.schemas.Environment,
    gcp_token: str,
) -> List[
    Tuple[Literal[False], str, str, None, None, None]
    | Tuple[Literal[True], None, str, str, str, str]
]:
    secret_names = []

    if not env.secrets:
        return []

    async with httpx.AsyncClient(http2=True, timeout=60.0) as client:
        client.base_url = httpx.URL("https://secretmanager.googleapis.com")
        client.headers = httpx.Headers(
            {
                "Accept": "application/json; charset=utf-8",
                "Authorization": f"Bearer {gcp_token}",
            }
        )

        for sec in env.secrets.__root__:
            k = hashlib.sha256(
                f"{plan_id}-{str(env.id)}-{sec.key}".encode("utf-8")
            ).hexdigest()
            secret_name = f"SEC-{k}"
            r = await client.post(
                f"/v1/projects/{project_id}/secrets",
                params={"secretId": secret_name},
                json={"replication": {"automatic": {}}},
            )
            if r.status_code > 399:
                raise PlanFailedError(
                    plan_id,
                    f"Failed to create secret '{sec.key}' env:{str(env.id)} "
                    f"{r.status_code} => {r.json()}",
                )

            sec_value = b64encode(sec.value.get_secret_value().encode("utf-8"))

            r = await client.post(
                f"/v1/projects/{project_id}/secrets/{secret_name}:addVersion",
                json={"payload": {"data": sec_value.decode("utf-8")}},
            )
            if r.status_code > 399:
                raise PlanFailedError(
                    plan_id,
                    f"Failed to add version '{sec.key}' env:{str(env.id)}  "
                    f"{r.status_code} => {r.json()}",
                )

            if isinstance(sec, environment.schemas.EnvironmentSecret):
                secret_names.append(
                    (False, sec.var_name, secret_name, None, None, None)
                )
            else:
                secret_names.append(
                    (  # type: ignore
                        True,
                        None,
                        secret_name,
                        sec.file,
                        sec.mount,
                        secrets.token_hex(8),
                    )
                )

    return secret_names  # type: ignore


async def store_agent_token_as_secret(
    project_id: str, org_id: str, user_id: str, plan_id: str, gcp_token: str
) -> str:
    secret_name = f"RAT_{plan_id}"

    async with SessionLocal() as db:
        agt = await agent.crud.get_user_internal_agent(
            db, org_id, user_id  # type: ignore
        )
        if not agt:
            raise PlanFailedError(
                plan_id, "failed to lookup internal agent to run plan"
            )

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
            raise PlanFailedError(
                plan_id,
                "Failed to create secret for Reliably cloud job's token: "
                f"{r.status_code} => {r.json()}",
            )

        token_payload = b64encode(cast(bytes, agt_token.token))

        r = await client.post(
            f"/v1/projects/{project_id}/secrets/{secret_name}:addVersion",
            json={"payload": {"data": token_payload.decode("utf-8")}},
        )
        if r.status_code > 399:
            raise PlanFailedError(
                plan_id,
                "Failed to add secret version for Reliably cloud job's token: "
                f"{r.status_code} => {r.json()}",
            )

    return secret_name


async def delete_cloud_resources(
    plan: schemas.Plan,
    dep: deployment.schemas.DeploymentReliablyCloudDefinition,
    env: environment.schemas.Environment | None,
) -> None:
    plan_id = str(plan.id)
    job_name = f"plan-{plan_id}"
    secret_name = f"RAT_{plan_id}"
    base_url = (
        f"https://{dep.location}-run.googleapis.com/apis/run.googleapis.com"
    )

    tk, project_id = await get_gcp_token(audience=base_url)
    if not tk or not project_id:
        raise PlanFailedError(
            plan_id, "failed to lookup credentials or project_id"
        )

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
                raise PlanFailedError(
                    str(plan.id),
                    "Failed to delete Reliably scheduler job"
                    f"{r.status_code} => {r.text}",
                )

        r = await client.delete(f"/v1/namespaces/{project_id}/jobs/{job_name}")
        if r.status_code > 399 and r.status_code != 404:
            raise PlanFailedError(
                str(plan.id),
                "Failed to delete Reliably job" f"{r.status_code} => {r.text}",
            )

        secret_url = f"https://secretmanager.googleapis.com/v1/projects/{project_id}/secrets/{secret_name}"  # noqa
        r = await client.delete(secret_url)
        if r.status_code > 399 and r.status_code != 404:
            raise PlanFailedError(
                plan_id,
                "Failed to delete secret for Reliably cloud job's token: "
                f"{r.status_code} => {r.json()}",
            )

        secret_name = f"SET-{plan_id}-settings"
        secret_url = f"https://secretmanager.googleapis.com/v1/projects/{project_id}/secrets/{secret_name}"  # noqa
        r = await client.delete(secret_url)
        if r.status_code > 399 and r.status_code != 404:
            raise PlanFailedError(
                plan_id,
                "Failed to delete secret for Reliably settings: "
                f"{r.status_code} => {r.json()}",
            )

        secret_name = f"SET-{plan_id}-var-file"
        secret_url = f"https://secretmanager.googleapis.com/v1/projects/{project_id}/secrets/{secret_name}"  # noqa
        r = await client.delete(secret_url)
        if r.status_code > 399 and r.status_code != 404:
            raise PlanFailedError(
                plan_id,
                "Failed to delete secret for Reliably var file: "
                f"{r.status_code} => {r.json()}",
            )

        if env and env.secrets:
            for sec in env.secrets.__root__:
                m = f"{plan_id}-{str(env.id)}-{sec.key}"
                k = hashlib.sha256(m.encode("utf-8")).hexdigest()
                secret_name = f"SEC-{k}"

                secret_url = f"https://secretmanager.googleapis.com/v1/projects/{project_id}/secrets/{secret_name}"  # noqa
                r = await client.delete(secret_url)
                if r.status_code > 399 and r.status_code != 404:
                    raise PlanFailedError(
                        plan_id,
                        f"Failed to delete secret {m}"
                        f"{r.status_code} => {r.json()}",
                    )


async def store_settings(
    project_id: str,
    plan_id: str,
    integrations: List[integration.schemas.IntegrationFull],
    gcp_token: str,
) -> str | None:
    if not integrations:
        return None

    controls = get_integrations_as_a_settings_representation(integrations)

    async with httpx.AsyncClient(http2=True, timeout=60.0) as client:
        client.base_url = httpx.URL("https://secretmanager.googleapis.com")
        client.headers = httpx.Headers(
            {
                "Accept": "application/json; charset=utf-8",
                "Authorization": f"Bearer {gcp_token}",
            }
        )

        secret_name = f"SET-{str(plan_id)}-settings"
        r = await client.post(
            f"/v1/projects/{project_id}/secrets",
            params={"secretId": secret_name},
            json={"replication": {"automatic": {}}},
        )
        if r.status_code > 399:
            raise PlanFailedError(
                plan_id,
                f"Failed to create a secret to hold plan '{plan_id}' settings "
                f"{r.status_code} => {r.json()}",
            )

        sec_value = b64encode(controls.encode("utf-8"))

        r = await client.post(
            f"/v1/projects/{project_id}/secrets/{secret_name}:addVersion",
            json={"payload": {"data": sec_value.decode("utf-8")}},
        )
        if r.status_code > 399:
            raise PlanFailedError(
                plan_id,
                f"Failed to add a secret version for plan '{plan_id}' settings "
                f"{r.status_code} => {r.json()}",
            )

    logger.info(f"Stored '{secret_name}' to hold plan '{plan_id}' settings")

    return secret_name


async def store_var_file(
    project_id: str,
    plan_id: str,
    integrations: List[integration.schemas.IntegrationFull],
    gcp_token: str,
) -> str | None:
    if not integrations:
        return None

    var_file = create_var_file_from_integrations(integrations)

    async with httpx.AsyncClient(http2=True, timeout=60.0) as client:
        client.base_url = httpx.URL("https://secretmanager.googleapis.com")
        client.headers = httpx.Headers(
            {
                "Accept": "application/json; charset=utf-8",
                "Authorization": f"Bearer {gcp_token}",
            }
        )

        secret_name = f"SET-{str(plan_id)}-var-file"
        r = await client.post(
            f"/v1/projects/{project_id}/secrets",
            params={"secretId": secret_name},
            json={"replication": {"automatic": {}}},
        )
        if r.status_code > 399:
            raise PlanFailedError(
                plan_id,
                f"Failed to create var file for plan '{plan_id}'"
                f"{r.status_code} => {r.json()}",
            )

        sec_value = b64encode(var_file)

        r = await client.post(
            f"/v1/projects/{project_id}/secrets/{secret_name}:addVersion",
            json={"payload": {"data": sec_value.decode("utf-8")}},
        )
        if r.status_code > 399:
            raise PlanFailedError(
                plan_id,
                f"Failed to add a secret version for plan '{plan_id}' var file "
                f"{r.status_code} => {r.json()}",
            )

    logger.info(f"Stored '{secret_name}' to hold plan '{plan_id}' var file")

    return secret_name
