import hashlib
import logging
from base64 import b64encode
from typing import Any, Dict

import httpx
import orjson

from app.task import get_gcp_token, get_org_id_hash_prefix

from . import errors, schemas

__all__ = ["delete_integration_secrets", "store_integration_secrets"]
logger = logging.getLogger()


async def store_integration_secrets(
    integration: schemas.IntegrationFull,
) -> None:
    environment = integration.environment
    if not environment or not environment.secrets.__root__:
        return None

    integration_id = str(integration.id)

    tk, project_id = await get_gcp_token()
    if not tk or not project_id:
        raise errors.IntegrationSecretCreationError(
            integration_id,
            "failed to get a GCP token to create integration secrets",
        )

    controls = create_controls_from_integration(integration)
    varfile = create_varfile_from_integration(integration)
    prefix = get_org_id_hash_prefix(str(integration.org_id))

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

        secret_name = f"{prefix}_INT-{integration_id}-control"
        r = await client.post(
            f"/secrets",
            params={"secretId": secret_name},
            json={"replication": {"automatic": {}}},
        )
        if r.status_code > 399:
            raise errors.IntegrationSecretCreationError(
                integration_id,
                f"failed to create a secret to hold integration controls "
                f"{r.status_code} => {r.text}",
            )
        logger.info(f"Secret added: {secret_name}")

        sec_value = b64encode(controls)
        r = await client.post(
            f"/secrets/{secret_name}:addVersion",
            json={"payload": {"data": sec_value.decode("utf-8")}},
        )
        if r.status_code > 399:
            raise errors.IntegrationSecretCreationError(
                integration_id,
                f"Failed to add a secret version for integration controls "
                f"{r.status_code} => {r.text}",
            )
        logger.info(f"Secret version added: {secret_name}")

        secret_name = f"{prefix}_INT-{integration_id}-varfile"
        r = await client.post(
            f"/secrets",
            params={"secretId": secret_name},
            json={"replication": {"automatic": {}}},
        )
        if r.status_code > 399:
            raise errors.IntegrationSecretCreationError(
                integration_id,
                f"failed to create a secret to hold integration varfile "
                f"{r.status_code} => {r.text}",
            )
        logger.info(f"Secret added: {secret_name}")

        sec_value = b64encode(varfile)
        r = await client.post(
            f"/secrets/{secret_name}:addVersion",
            json={"payload": {"data": sec_value.decode("utf-8")}},
        )
        if r.status_code > 399:
            raise errors.IntegrationSecretCreationError(
                integration_id,
                f"Failed to add a secret version for integration varfile "
                f"{r.status_code} => {r.text}",
            )
        logger.info(f"Secret version added: {secret_name}")

        for sec in environment.secrets.__root__:
            m = f"{integration_id}-{sec.key}"
            k = hashlib.sha256(m.encode("utf-8")).hexdigest()
            secret_name = f"{prefix}_SEC-INT-{k}"
            r = await client.post(
                f"/secrets",
                params={"secretId": secret_name},
                json={"replication": {"automatic": {}}},
            )
            if r.status_code > 399:
                raise errors.IntegrationSecretCreationError(
                    integration_id,
                    f"Failed to create secret '{sec.key}' "
                    f"integration:{integration_id} "
                    f"{r.status_code} => {r.text}",
                )
            logger.info(f"Secret added: {secret_name}")

            sec_value = b64encode(sec.value.get_secret_value().encode("utf-8"))

            r = await client.post(
                f"/secrets/{secret_name}:addVersion",
                json={"payload": {"data": sec_value.decode("utf-8")}},
            )
            if r.status_code > 399:
                raise errors.IntegrationSecretCreationError(
                    integration_id,
                    f"Failed to add version '{sec.key}' "
                    f"integration:{integration_id}  "
                    f"{r.status_code} => {r.text}",
                )
            logger.info(f"Secret version added: {secret_name}")


async def delete_integration_secrets(
    integration: schemas.IntegrationFull,
) -> None:
    environment = integration.environment
    if not environment or not environment.secrets.__root__:
        return None

    integration_id = str(integration.id)
    prefix = get_org_id_hash_prefix(str(integration.org_id))

    tk, project_id = await get_gcp_token()
    if not tk or not project_id:
        logger.error(
            f"failed to get a GCP token to delete integration {integration_id}"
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

        secret_name = f"{prefix}_INT-{integration_id}-control"
        r = await client.delete(f"/secrets/{secret_name}")
        if r.status_code > 399 and r.status_code != 404:
            logger.error(
                f"failed to delete integration secret {secret_name}",
                f"{r.status_code} => {r.text}",
            )
        else:
            logger.info(f"Secret deleted: {secret_name}")

        secret_name = f"{prefix}_INT-{integration_id}-varfile"
        r = await client.delete(f"/secrets/{secret_name}")
        if r.status_code > 399 and r.status_code != 404:
            logger.error(
                f"failed to delete integration secret {secret_name}",
                f"{r.status_code} => {r.text}",
            )
        else:
            logger.info(f"Secret deleted: {secret_name}")

        for sec in environment.secrets.__root__:
            m = f"{integration_id}-{sec.key}"
            k = hashlib.sha256(m.encode("utf-8")).hexdigest()
            secret_name = f"{prefix}_SEC-INT-{k}"
            r = await client.delete(f"/secrets/{secret_name}")
            if r.status_code > 399 and r.status_code != 404:
                logger.error(
                    f"failed to delete integration '{integration_id}' "
                    f"secret {secret_name} ",
                    f"{r.status_code} => {r.text}",
                )
            else:
                logger.info(f"Secret deleted: {secret_name}")

    return None


###############################################################################
# Private functions
###############################################################################
def get_control_from_integration(
    integration: schemas.Integration,
) -> Dict[str, Any] | None:
    match integration.provider:  # noqa
        case "slack":
            return {
                "name": "reliably-integration-slack",
                "provider": {
                    "type": "python",
                    "module": "chaosslack.control",
                    "secrets": ["reliably-integration-slack"],
                },
            }
        case "opentelemetry":
            return {
                "name": "reliably-integration-opentelemetry",
                "provider": {
                    "type": "python",
                    "module": "chaostracing.oltp",
                },
            }

    return None


def create_controls_from_integration(
    integration: schemas.Integration | schemas.IntegrationFull,
) -> bytes:
    controls = {}

    match integration.provider:  # noqa
        case "slack":
            controls["reliably-integration-slack"] = {
                "provider": {
                    "type": "python",
                    "module": "chaosslack.control",
                    "secrets": ["reliably-integration-slack"],
                },
            }
        case "opentelemetry":
            controls["reliably-integration-opentelemetry"] = {
                "provider": {
                    "type": "python",
                    "module": "chaostracing.oltp",
                },
            }

    return orjson.dumps(controls, option=orjson.OPT_INDENT_2)


def create_varfile_from_integration(
    integration: schemas.IntegrationFull,
) -> bytes:
    var_info: Dict[str, Any] = {"configuration": {}, "secrets": {}}

    match integration.provider:  # noqa
        case "slack":
            token = get_value_from_secrets(integration, "slack-token")
            var_info["secrets"]["reliably-integration-slack"] = {"token": token}
        case "opentelemetry":
            sa = get_value_from_secrets(integration, "service-account")
            var_info["configuration"]["otel_gcp_service_account"] = sa

    return orjson.dumps(var_info, option=orjson.OPT_INDENT_2)


def get_value_from_secrets(
    intg: schemas.IntegrationFull,
    key: str,
    default: str = "",
) -> str:
    for s in intg.environment.secrets.__root__:
        if s.key == key:
            return s.value.get_secret_value()

    return default
