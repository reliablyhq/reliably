import asyncio
from typing import Final, List

import httpx
from opentelemetry.trace.status import Status, StatusCode

from app.observability import span
from app.task import get_gcp_token

from . import errors, models

__all__ = ["create_cloud_resources", "delete_cloud_project"]
SERVICES: Final = (
    "compute.googleapis.com",
    "iam.googleapis.com",
    "container.googleapis.com",
    "servicenetworking.googleapis.com",
    "vpcaccess.googleapis.com",
    "run.googleapis.com",
    "monitoring.googleapis.com",
    "secretmanager.googleapis.com",
)


async def create_cloud_resources(org: models.Organization) -> None:
    org_id = str(org.id)

    tk, project_id = await get_gcp_token()
    if not tk or not project_id:
        raise errors.CloudOrganizationCreationError(
            org_id, "failed to lookup credentials or project_id"
        )

    await create_cloud_project(org, tk, project_id)

    await asyncio.gather(
        cloud_project_enable_services(org, tk, project_id),
        cloud_project_set_billing_info(org, tk, project_id),
        cloud_project_create_service_accounts(org, tk, project_id),
    )


async def create_cloud_project(
    org: models.Organization, token: str, project_id: str
) -> None:
    org_id = str(org.id)
    project_name = str(org.project_name)
    attrs = {"org_id": org_id, "project_name": project_name}

    with span("create-cloud-project", attributes=attrs) as s:
        async with httpx.AsyncClient(http2=True, timeout=60.0) as client:
            client.base_url = httpx.URL(
                "https://cloudresourcemanager.googleapis.com"
            )
            client.headers = httpx.Headers(
                {
                    "Accept": "application/json; charset=utf-8",
                    "Authorization": f"Bearer {token}",
                }
            )

            r = await client.get(
                "/v3/folders:search",
                params={
                    "pageSize": 1,
                    "query": "displayName=orgs AND state=ACTIVE",
                },
            )
            if r.status_code > 399:
                s.set_status(Status(StatusCode.ERROR))
                raise errors.CloudOrganizationCreationError(
                    org_id,
                    "Failed to retrieve folder: "
                    f"{r.status_code} => {r.json()}",
                )

            folder_name = r.json()["folders"]["name"]

            r = await client.post(
                "/v3/projects",
                json={
                    "project_name": project_name,
                    "parent": folder_name,
                    "labels": {"org_id": org_id},
                },
            )
            if r.status_code > 399:
                s.set_status(Status(StatusCode.ERROR))
                raise errors.CloudOrganizationCreationError(
                    org_id,
                    "Failed to create cloud project for org: "
                    f"{r.status_code} => {r.json()}",
                )


async def delete_cloud_project(
    org: models.Organization, token: str, project_id: str
) -> None:
    org_id = str(org.id)
    attrs = {"org_id": org_id, "project_id": project_id}

    with span("delete-cloud-project", attributes=attrs) as s:
        async with httpx.AsyncClient(http2=True, timeout=60.0) as client:
            client.base_url = httpx.URL("https://iam.googleapis.com")
            client.headers = httpx.Headers(
                {
                    "Accept": "application/json; charset=utf-8",
                    "Authorization": f"Bearer {token}",
                }
            )

            r = await client.delete(f"/v3/projects/{org.project_name}")
            if r.status_code > 399:
                s.set_status(Status(StatusCode.ERROR))
                raise errors.CloudOrganizationDeletionError(
                    org_id,
                    "Failed to delete cloud project: "
                    f"{r.status_code} => {r.json()}",
                )


async def cloud_project_enable_services(
    org: models.Organization, token: str, project_id: str
) -> None:
    org_id = str(org.id)
    project_name = str(org.project_name)
    attrs = {"org_id": org_id, "project_name": project_name}

    with span("cloud-project-enable-services", attributes=attrs):

        async def enable_svc(svc: str) -> None:
            async with httpx.AsyncClient(http2=True, timeout=60.0) as client:
                client.base_url = httpx.URL(
                    "https://serviceusage.googleapis.com"
                )
                client.headers = httpx.Headers(
                    {
                        "Accept": "application/json; charset=utf-8",
                        "Authorization": f"Bearer {token}",
                    }
                )

            attrs = {
                "org_id": org_id,
                "project_name": project_name,
                "service_name": svc,
            }
            with span("cloud-project-enable-service", attributes=attrs) as s:
                r = await client.get(f"/v1/{svc}:enable")
                if r.status_code > 399:
                    s.set_status(Status(StatusCode.ERROR))
                    raise errors.CloudOrganizationCreationError(
                        org_id,
                        f"Failed to enable service {svc}: "
                        f"{r.status_code} => {r.json()}",
                    )

        await asyncio.gather(*[enable_svc(svc) for svc in SERVICES])


async def cloud_project_set_billing_info(
    org: models.Organization, token: str, project_id: str
) -> None:
    org_id = str(org.id)
    project_name = str(org.project_name)
    attrs = {"org_id": org_id, "project_name": project_name}

    with span("cloud-project-set-billing-info", attributes=attrs) as s:
        async with httpx.AsyncClient(http2=True, timeout=60.0) as client:
            client.base_url = httpx.URL("https://cloudbilling.googleapis.com")
            client.headers = httpx.Headers(
                {
                    "Accept": "application/json; charset=utf-8",
                    "Authorization": f"Bearer {token}",
                }
            )

            r = await client.get(
                f"/v1/{project_id}/billingInfo",
            )
            if r.status_code > 399:
                s.set_status(Status(StatusCode.ERROR))
                raise errors.CloudOrganizationCreationError(
                    org_id,
                    f"Failed to retrieve billing from current project: "
                    f"{r.status_code} => {r.json()}",
                )

            billing_id = r.json()["billingAccountName"]

            r = await client.put(
                f"/v1/{project_name}/billingInfo",
                json={"billingAccountName": billing_id},
            )
            if r.status_code > 399:
                s.set_status(Status(StatusCode.ERROR))
                raise errors.CloudOrganizationCreationError(
                    org_id,
                    f"Failed to attach billing to project: "
                    f"{r.status_code} => {r.json()}",
                )


async def cloud_project_create_service_accounts(
    org: models.Organization, token: str, project_id: str
) -> None:
    org_id = str(org.id)
    project_name = str(org.project_name)
    attrs = {"org_id": org_id, "project_name": project_name}

    with span("cloud-project-service-accounts", attributes=attrs):
        await asyncio.gather(
            cloud_project_create_service_account(
                org,
                token,
                "cloud-job",
                "Plan Runner",
                ["roles/secretmanager.secretAccessor"],
            ),
            cloud_project_create_service_account(
                org,
                token,
                "plan-job",
                "Plan Scheduler",
                ["roles/run.invoker", "roles/iam.serviceAccountUser"],
            ),
        )


async def cloud_project_create_service_account(
    org: models.Organization,
    token: str,
    sa_name: str,
    sa_desc: str,
    roles: List[str],
) -> None:
    org_id = str(org.id)
    project_name = str(org.project_name)
    sa_email = f"{sa_name}@{project_name}.iam.gserviceaccount.com"

    attrs = {"org_id": org_id, "project_name": project_name, "sa": sa_email}

    with span("cloud-project-service-account", attributes=attrs) as s:
        async with httpx.AsyncClient(http2=True, timeout=60.0) as client:
            client.base_url = httpx.URL("https://iam.googleapis.com")
            client.headers = httpx.Headers(
                {
                    "Accept": "application/json; charset=utf-8",
                    "Authorization": f"Bearer {token}",
                }
            )

            r = await client.post(
                f"/v1/projects/{project_name}/serviceAccounts",
                json={
                    "accountId": sa_name,
                    "serviceAccount": {
                        "description": sa_desc,
                        "displayName": sa_desc,
                    },
                },
            )
            if r.status_code > 399:
                s.set_status(Status(StatusCode.ERROR))
                raise errors.CloudOrganizationCreationError(
                    org_id,
                    f"Failed to create job service account: "
                    f"{r.status_code} => {r.json()}",
                )

            r = await client.post(
                f"/v1/projects/{project_name}:getIamPolicy",
                params={"alt": "json"},
            )
            if r.status_code > 399:
                s.set_status(Status(StatusCode.ERROR))
                raise errors.CloudOrganizationCreationError(
                    org_id,
                    f"Failed to retrieve policies: "
                    f"{r.status_code} => {r.json()}",
                )

            policies = r.json()

            for role in roles:
                for binding in policies["bindings"]:
                    if binding["role"] == role:
                        binding["members"].append(f"serviceAccount:{sa_email}")
                else:
                    policies["bindings"].append(
                        {"role": role, "members": [sa_email]}
                    )

            policies["version"] = 3

            r = await client.post(
                f"/v1/projects/{project_name}:setIamPolicy",
                json={"policy": policies},
            )
            if r.status_code > 399:
                s.set_status(Status(StatusCode.ERROR))
                raise errors.CloudOrganizationCreationError(
                    org_id,
                    f"Failed to set updated policies: "
                    f"{r.status_code} => {r.json()}",
                )
