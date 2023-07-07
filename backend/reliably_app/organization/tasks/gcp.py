import asyncio
import logging
import secrets
from typing import Any, Dict, List, Optional

import httpx
from opentelemetry.trace.status import Status, StatusCode

from reliably_app.database import SessionLocal
from reliably_app.observability import span
from reliably_app.organization import crud, errors, models
from reliably_app.task import (
    get_gcp_token,
    get_org_id_hash_prefix,
    get_project_number,
)

__all__ = ["create_cloud_resources"]
logger = logging.getLogger("reliably_app")


async def create_cloud_resources(org: models.Organization) -> None:
    org_id = str(org.id)
    attrs = {"org_id": org_id}

    with span("cloud-create-resources", attributes=attrs):
        tk, project_id = await get_gcp_token()
        if not tk or not project_id:
            raise errors.CloudOrganizationCreationError(
                org_id, "failed to lookup credentials or project_id"
            )

        uniq = secrets.token_hex(4)

        await cloud_project_create_role(org, tk, project_id, uniq)
        await cloud_project_create_service_accounts(org, tk, project_id, uniq)


async def cloud_project_create_role(
    org: models.Organization,
    token: str,
    project_id: str,
    uniq: str,
) -> None:
    org_id = str(org.id)
    role_name = f"reliably.org_{org_id.replace('-', '_')}__{uniq}"

    attrs = {"org_id": org_id, "project_id": project_id, "role": role_name}

    with span("cloud-role", attributes=attrs) as s:
        async with httpx.AsyncClient(http2=True, timeout=60.0) as client:
            client.base_url = httpx.URL("https://iam.googleapis.com")
            client.headers = httpx.Headers(
                {
                    "Accept": "application/json; charset=utf-8",
                    "Authorization": f"Bearer {token}",
                }
            )

            r = await client.post(
                f"/v1/projects/{project_id}/roles",
                json={
                    "roleId": role_name,
                    "role": {
                        "title": f"Scope for org '{org.name}' [{org_id}]",
                        "includedPermissions": [
                            "secretmanager.versions.access",
                        ],
                    },
                },
            )

            if r.status_code == 409:
                return

            if r.status_code > 399:
                s.set_status(Status(StatusCode.ERROR))
                raise errors.CloudOrganizationCreationError(
                    org_id,
                    f"Failed to create role: " f"{r.status_code} => {r.json()}",
                )

        async with SessionLocal() as db:
            await crud.set_role_name(db, org_id, role_name)


async def cloud_project_create_service_accounts(
    org: models.Organization,
    token: str,
    project_id: str,
    uniq: str,
) -> None:
    org_id = str(org.id)
    org_id_hash = get_org_id_hash_prefix(org_id)

    role_name = f"roles/reliably.org_{org_id.replace('-', '_')}__{uniq}"
    role_name = f"projects/{project_id}/{role_name}"

    attrs = {
        "org_id": org_id,
        "project_id": project_id,
        "org_id_hash": org_id_hash,
        "role_name": role_name,
    }

    with span("cloud-service-accounts", attributes=attrs) as s:
        project_num = await get_project_number()
        if not project_num:
            s.set_status(Status(StatusCode.ERROR))
            raise errors.CloudOrganizationCreationError(
                org_id, "Failed to retrieve project number to create role"
            )

        expression = "(resource.type == 'secretmanager.googleapis.com/SecretVersion')"  # noqa
        expression = f"{expression} && (resource.name.startsWith('projects/{project_num}/secrets/{org_id_hash}_'))"  # noqa: E501

        await cloud_project_create_service_account(
            org,
            token,
            project_id,
            f"cloud-{org_id_hash}-{uniq}",
            f"Plan Runner Org {org_id}",
            f"Plan Runner for org '{org.name}' [{org_id}]",
            [role_name],
            condition={
                "title": f"org-{org_id_hash}",
                "description": f"Org {org_id} secret scope",
                "expression": expression,
            },
        )


async def cloud_project_create_service_account(
    org: models.Organization,
    token: str,
    project_id: str,
    sa_name: str,
    sa_display_name: str,
    sa_desc: str,
    roles: List[str],
    condition: Optional[Dict[str, Any]] = None,
) -> None:
    org_id = str(org.id)
    sa_email = f"{sa_name}@{project_id}.iam.gserviceaccount.com"

    attrs = {"org_id": org_id, "project_id": project_id, "sa": sa_email}

    with span("cloud-service-account", attributes=attrs) as s:
        async with httpx.AsyncClient(http2=True, timeout=60.0) as client:
            client.base_url = httpx.URL("https://iam.googleapis.com")
            client.headers = httpx.Headers(
                {
                    "Accept": "application/json; charset=utf-8",
                    "Authorization": f"Bearer {token}",
                }
            )

            r = await client.post(
                f"/v1/projects/{project_id}/serviceAccounts",
                json={
                    "accountId": sa_name,
                    "serviceAccount": {
                        "description": sa_desc,
                        "displayName": sa_display_name,
                    },
                },
            )

            if r.status_code == 409:
                return

            if r.status_code > 399:
                s.set_status(Status(StatusCode.ERROR))
                raise errors.CloudOrganizationCreationError(
                    org_id,
                    f"Failed to create job service account: "
                    f"{r.status_code} => {r.json()}",
                )

            client.base_url = httpx.URL(
                "https://cloudresourcemanager.googleapis.com"
            )
            r = await client.post(
                f"/v1/projects/{project_id}:getIamPolicy",
                params={"alt": "json"},
                json={"options": {"requestedPolicyVersion": 3}},
            )
            if r.status_code > 399:
                s.set_status(Status(StatusCode.ERROR))
                raise errors.CloudOrganizationCreationError(
                    org_id,
                    f"Failed to retrieve policies: "
                    f"{r.status_code} => {r.text}",
                )

            policies = r.json()

            for role in roles:
                binding = {
                    "role": role,
                    "members": [f"serviceAccount:{sa_email}"],
                }
                if condition:
                    binding["condition"] = condition  # type: ignore
                policies["bindings"].append(binding)

            policies["version"] = 3

            for i in range(5):
                r = await client.post(
                    f"/v1/projects/{project_id}:setIamPolicy",
                    json={"policy": policies},
                )
                if r.status_code < 300:
                    break

                if r.status_code == 403:
                    logger.warning(
                        f"Failed to set policy on role [{i}] {r.json()}"
                    )
                    await asyncio.sleep(1)
                    continue

                if r.status_code > 399:
                    s.set_status(Status(StatusCode.ERROR))
                    raise errors.CloudOrganizationCreationError(
                        org_id,
                        f"Failed to set updated role policies: "
                        f"{r.status_code} => {r.json()}",
                    )

        async with SessionLocal() as db:
            await crud.set_service_account(db, org_id, sa_email)
