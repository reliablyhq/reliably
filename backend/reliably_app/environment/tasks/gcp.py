import hashlib
import logging
from base64 import b64encode

import httpx

from reliably_app.environment import errors, schemas
from reliably_app.task import get_gcp_token, get_org_id_hash_prefix

__all__ = [
    "delete_environment_secrets",
    "store_environment_secrets",
    "update_environment_secret",
    "remove_environment_secret",
]
logger = logging.getLogger("reliably_app")


async def store_environment_secrets(
    environment: schemas.Environment,
) -> None:
    if not environment.secrets.__root__:
        return None

    env_id = str(environment.id)
    prefix = get_org_id_hash_prefix(str(environment.org_id))

    tk, project_id = await get_gcp_token()
    if not tk or not project_id:
        raise errors.EnvironmentSecretCreationError(
            env_id, "failed to get a GCP token to create environment secrets"
        )

    async with httpx.AsyncClient(http2=True, timeout=60.0) as client:
        client.base_url = httpx.URL(
            f"https://secretmanager.googleapis.com/v1/projects/{project_id}"
        )
        client.headers = httpx.Headers(
            {
                "Accept": "application/json; charset=utf-8",
                "Authorization": f"Bearer {tk}",
            }
        )

        for sec in environment.secrets.__root__:
            m = f"{env_id}-{sec.key}"
            k = hashlib.sha256(m.encode("utf-8")).hexdigest()
            secret_name = f"{prefix}_SEC-{k}"
            r = await client.post(
                "/secrets",
                params={"secretId": secret_name},
                json={"replication": {"automatic": {}}},
            )
            if r.status_code > 399:
                raise errors.EnvironmentSecretCreationError(
                    env_id,
                    f"Failed to create secret '{sec.key}' env:{env_id} "
                    f"{r.status_code} => {r.text}",
                )

            sec_value = b64encode(sec.value.get_secret_value().encode("utf-8"))

            r = await client.post(
                f"/secrets/{secret_name}:addVersion",
                json={"payload": {"data": sec_value.decode("utf-8")}},
            )
            if r.status_code > 399:
                raise errors.EnvironmentSecretCreationError(
                    env_id,
                    f"Failed to add version '{sec.key}' env:{env_id}  "
                    f"{r.status_code} => {r.text}",
                )


async def delete_environment_secrets(environment: schemas.Environment) -> None:
    if not environment.secrets.__root__:
        return None

    env_id = str(environment.id)
    prefix = get_org_id_hash_prefix(str(environment.org_id))

    tk, project_id = await get_gcp_token()
    if not tk or not project_id:
        logger.error(
            f"failed to get a GCP token to delete environment {env_id}"
        )
        return None

    async with httpx.AsyncClient(http2=True, timeout=60.0) as client:
        client.base_url = httpx.URL(
            f"https://secretmanager.googleapis.com/v1/projects/{project_id}"
        )
        client.headers = httpx.Headers(
            {
                "Accept": "application/json; charset=utf-8",
                "Authorization": f"Bearer {tk}",
            }
        )

        for sec in environment.secrets.__root__:
            m = f"{env_id}-{sec.key}"
            k = hashlib.sha256(m.encode("utf-8")).hexdigest()
            secret_name = f"{prefix}_SEC-{k}"

            secret_url = f"https://secretmanager.googleapis.com/v1/projects/{project_id}/secrets/{secret_name}"  # noqa
            r = await client.delete(secret_url)
            if r.status_code > 399 and r.status_code != 404:
                logger.error(
                    f"failed to delete environment secret: {env_id} ",
                    f"{r.status_code} => {r.text}",
                )


async def update_environment_secret(
    environment: schemas.Environment,
    new_sec: schemas.EnvironmentSecretAsFile | schemas.EnvironmentSecret,
) -> None:
    env_id = str(environment.id)
    prefix = get_org_id_hash_prefix(str(environment.org_id))

    tk, project_id = await get_gcp_token()
    if not tk or not project_id:
        raise errors.EnvironmentSecretCreationError(
            env_id, "failed to get a GCP token to edit environment secrets"
        )

    async with httpx.AsyncClient(http2=True, timeout=60.0) as client:
        client.base_url = httpx.URL(
            f"https://secretmanager.googleapis.com/v1/projects/{project_id}"
        )
        client.headers = httpx.Headers(
            {
                "Accept": "application/json; charset=utf-8",
                "Authorization": f"Bearer {tk}",
            }
        )
        m = f"{env_id}-{new_sec.key}"
        k = hashlib.sha256(m.encode("utf-8")).hexdigest()
        secret_name = f"{prefix}_SEC-{k}"
        r = await client.post(
            "/secrets",
            params={"secretId": secret_name},
            json={"replication": {"automatic": {}}},
        )
        if r.status_code > 399 and r.status_code != 409:
            raise errors.EnvironmentSecretCreationError(
                env_id,
                f"Failed to edit secret '{new_sec.key}' env:{env_id} "
                f"{r.status_code} => {r.text}",
            )

        sec_value = b64encode(new_sec.value.get_secret_value().encode("utf-8"))

        r = await client.post(
            f"/secrets/{secret_name}:addVersion",
            json={"payload": {"data": sec_value.decode("utf-8")}},
        )
        if r.status_code > 399:
            raise errors.EnvironmentSecretCreationError(
                env_id,
                f"Failed to add version '{new_sec.key}' env:{env_id}  "
                f"{r.status_code} => {r.text}",
            )


async def remove_environment_secret(
    environment: schemas.Environment,
    key: str,
) -> None:
    env_id = str(environment.id)
    prefix = get_org_id_hash_prefix(str(environment.org_id))

    tk, project_id = await get_gcp_token()
    if not tk or not project_id:
        raise errors.EnvironmentSecretCreationError(
            env_id, "failed to get a GCP token to edit environment secrets"
        )

    async with httpx.AsyncClient(http2=True, timeout=60.0) as client:
        client.base_url = httpx.URL(
            f"https://secretmanager.googleapis.com/v1/projects/{project_id}"
        )
        client.headers = httpx.Headers(
            {
                "Accept": "application/json; charset=utf-8",
                "Authorization": f"Bearer {tk}",
            }
        )
        m = f"{env_id}-{key}"
        k = hashlib.sha256(m.encode("utf-8")).hexdigest()
        secret_name = f"{prefix}_SEC-{k}"

        secret_url = f"https://secretmanager.googleapis.com/v1/projects/{project_id}/secrets/{secret_name}"  # noqa
        r = await client.delete(secret_url)
        if r.status_code > 399 and r.status_code != 404:
            logger.error(
                f"failed to delete environment secret: {env_id} ",
                f"{r.status_code} => {r.text}",
            )
