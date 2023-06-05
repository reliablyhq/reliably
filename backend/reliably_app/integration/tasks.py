import hashlib
import logging
from base64 import b64encode
from typing import Any, Dict

import httpx
import orjson

from reliably_app import environment
from reliably_app.integration import errors, schemas
from reliably_app.task import get_gcp_token, get_org_id_hash_prefix

__all__ = ["delete_integration_secrets", "store_integration_secrets"]
logger = logging.getLogger("reliably_app")


async def store_integration_secrets(
    integration: schemas.IntegrationFull,
) -> None:
    e = integration.environment
    if not e:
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
            "/secrets",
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
            "/secrets",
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

        for sec in e.secrets.__root__:
            m = f"{integration_id}-{sec.key}"
            k = hashlib.sha256(m.encode("utf-8")).hexdigest()
            secret_name = f"{prefix}_SEC-INT-{k}"
            r = await client.post(
                "/secrets",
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
    e = integration.environment
    if not e or not e.secrets.__root__:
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

        for sec in e.secrets.__root__:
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
    env: environment.schemas.Environment,
) -> Dict[str, Any] | None:
    suffix = hashlib.md5(integration.name.encode("utf-8")).hexdigest()  # nosec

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
        case "chatgpt":
            return remove_default_nones(
                {
                    "name": f"reliably-integration-chatgpt-{suffix}",
                    "provider": {
                        "type": "python",
                        "module": "chaosreliably.controls.chatgpt",
                        "arguments": {
                            "openai_model": {
                                "type": "env",
                                "key": "OPENAI_MODEL",
                            },
                        },
                    },
                }
            )
        case "prechecks":
            return remove_default_nones(
                {
                    "name": f"reliably-integration-prechecks-{suffix}",
                    "provider": {
                        "type": "python",
                        "module": "chaosreliably.controls.prechecks",
                        "arguments": {
                            "url": {
                                "type": "env",
                                "key": "RELIABLY_PRECHECKS_ENDPOINT",
                                "default": get_value_from_environment(
                                    "RELIABLY_PRECHECKS_ENDPOINT", env
                                ),
                            },
                            "auth": {
                                "type": "env",
                                "key": "RELIABLY_PRECHECKS_ENDPOINT_AUTH",
                            },
                        },
                    },
                }
            )
        case "safeguards":
            return remove_default_nones(
                {
                    "name": f"reliably-integration-safeguards-{suffix}",
                    "provider": {
                        "type": "python",
                        "module": "chaosreliably.controls.safeguards",
                        "arguments": {
                            "url": {
                                "type": "env",
                                "key": "RELIABLY_SAFEGUARDS_ENDPOINT",
                                "default": get_value_from_environment(
                                    "RELIABLY_PRECHECKS_ENDPOINT", env
                                ),
                            },
                            "frequency": {
                                "type": "env",
                                "key": "RELIABLY_SAFEGUARDS_FREQUENCY",
                                "default": get_value_from_environment(
                                    "RELIABLY_SAFEGUARDS_FREQUENCY", env
                                ),
                            },
                            "auth": {
                                "type": "env",
                                "key": "RELIABLY_SAFEGUARDS_ENDPOINT_AUTH",
                            },
                        },
                    },
                }
            )
        case "autopause":
            return remove_default_nones(
                {
                    "name": f"reliably-integration-autopause-{suffix}",
                    "provider": {
                        "type": "python",
                        "module": "chaosreliably.controls.autopause",
                        "arguments": {
                            "autopause": {
                                "method": {
                                    "actions": {
                                        "enabled": {
                                            "type": "env",
                                            "key": "RELIABLY_AUTOPAUSE_METHOD_ACTION_ENABLED",  # noqa: E501
                                            "default": get_value_from_environment(  # noqa: E501
                                                "RELIABLY_AUTOPAUSE_METHOD_ACTION_ENABLED",  # noqa: E501
                                                env,
                                            ),
                                        },
                                        "pause_duration": {
                                            "type": "env",
                                            "key": "RELIABLY_AUTOPAUSE_METHOD_ACTION_DURATION",  # noqa: E501
                                            "default": get_value_from_environment(  # noqa: E501
                                                "RELIABLY_AUTOPAUSE_METHOD_ACTION_DURATION",  # noqa: E501
                                                env,
                                            ),
                                        },
                                    },
                                    "probes": {
                                        "enabled": {
                                            "type": "env",
                                            "key": "RELIABLY_AUTOPAUSE_METHOD_PROBE_ENABLED",  # noqa: E501
                                            "default": get_value_from_environment(  # noqa: E501
                                                "RELIABLY_AUTOPAUSE_METHOD_PROBE_ENABLED",  # noqa: E501
                                                env,
                                            ),
                                        },
                                        "pause_duration": {
                                            "type": "env",
                                            "key": "RELIABLY_AUTOPAUSE_METHOD_PROBE_DURATION",  # noqa: E501
                                            "default": get_value_from_environment(  # noqa: E501
                                                "RELIABLY_AUTOPAUSE_METHOD_PROBE_DURATION",  # noqa: E501
                                                env,
                                            ),
                                        },
                                    },
                                },
                                "steady-state-hypothesis": {
                                    "enabled": {
                                        "type": "env",
                                        "key": "RELIABLY_AUTOPAUSE_SSH_ENABLED",
                                        "default": get_value_from_environment(
                                            "RELIABLY_AUTOPAUSE_SSH_ENABLED",
                                            env,
                                        ),
                                    },
                                    "pause_duration": {
                                        "type": "env",
                                        "key": "RELIABLY_AUTOPAUSE_SSH_DURATION",  # noqa: E501
                                        "default": get_value_from_environment(
                                            "RELIABLY_AUTOPAUSE_SSH_DURATION",
                                            env,
                                        ),
                                    },
                                },
                                "rollbacks": {
                                    "enabled": {
                                        "type": "env",
                                        "key": "RELIABLY_AUTOPAUSE_ROLLBACKS_ENABLED",  # noqa: E501
                                        "default": get_value_from_environment(
                                            "RELIABLY_AUTOPAUSE_ROLLBACKS_ENABLED",  # noqa: E501
                                            env,
                                        ),
                                    },
                                    "pause_duration": {
                                        "type": "env",
                                        "key": "RELIABLY_AUTOPAUSE_ROLLBACKS_DURATION",  # noqa: E501
                                        "default": get_value_from_environment(
                                            "RELIABLY_AUTOPAUSE_ROLLBACKS_DURATION",  # noqa: E501
                                            env,
                                        ),
                                    },
                                },
                            }
                        },
                    },
                }
            )

    return None


def create_controls_from_integration(
    integration: schemas.Integration | schemas.IntegrationFull,
) -> bytes:
    controls: Dict[str, Any] = {}
    suffix = hashlib.md5(integration.name.encode("utf-8")).hexdigest()  # nosec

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
        case "chatgpt":
            controls[f"reliably-integration-chatgpt-{suffix}"] = {
                "provider": {
                    "type": "python",
                    "module": "chaosreliably.controls.chatgpt",
                    "arguments": {
                        "openai_model": {
                            "type": "env",
                            "key": "OPENAI_MODEL",
                        },
                    },
                },
            }
        case "prechecks":
            controls[f"reliably-integration-prechecks-{suffix}"] = {
                "provider": {
                    "type": "python",
                    "module": "chaosreliably.controls.prechecks",
                    "arguments": {
                        "url": {
                            "type": "env",
                            "key": "RELIABLY_PRECHECKS_ENDPOINT",
                        },
                        "auth": {
                            "type": "env",
                            "key": "RELIABLY_PRECHECKS_ENDPOINT_AUTH",
                        },
                    },
                },
            }
        case "safeguards":
            controls[f"reliably-integration-safeguards-{suffix}"] = {
                "provider": {
                    "type": "python",
                    "module": "chaosreliably.controls.safeguards",
                    "arguments": {
                        "url": {
                            "type": "env",
                            "key": "RELIABLY_SAFEGUARDS_ENDPOINT",
                        },
                        "frequency": {
                            "type": "env",
                            "key": "RELIABLY_SAFEGUARDS_FREQUENCY",
                            "env_var_type": "float",
                        },
                        "auth": {
                            "type": "env",
                            "key": "RELIABLY_SAFEGUARDS_ENDPOINT_AUTH",
                        },
                    },
                },
            }
        case "autopause":
            controls[f"reliably-integration-autopause-{suffix}"] = {
                "provider": {
                    "type": "python",
                    "module": "chaosreliably.controls.autopause",
                    "arguments": {
                        "autopause": {
                            "method": {
                                "actions": {
                                    "enabled": {
                                        "type": "env",
                                        "key": "RELIABLY_AUTOPAUSE_METHOD_ACTION_ENABLED",  # noqa: E501
                                        "env_var_type": "float",
                                    },
                                    "pause_duration": {
                                        "type": "env",
                                        "key": "RELIABLY_AUTOPAUSE_METHOD_ACTION_DURATION",  # noqa: E501
                                    },
                                },
                                "probes": {
                                    "enabled": {
                                        "type": "env",
                                        "key": "RELIABLY_AUTOPAUSE_METHOD_PROBE_ENABLED",  # noqa: E501
                                    },
                                    "pause_duration": {
                                        "type": "env",
                                        "key": "RELIABLY_AUTOPAUSE_METHOD_PROBE_DURATION",  # noqa: E501
                                    },
                                },
                            },
                            "steady-state-hypothesis": {
                                "enabled": {
                                    "type": "env",
                                    "key": "RELIABLY_AUTOPAUSE_SSH_ENABLED",
                                },
                                "pause_duration": {
                                    "type": "env",
                                    "key": "RELIABLY_AUTOPAUSE_SSH_DURATION",
                                },
                            },
                            "rollbacks": {
                                "enabled": {
                                    "type": "env",
                                    "key": "RELIABLY_AUTOPAUSE_ROLLBACKS_ENABLED",  # noqa: E501
                                },
                                "pause_duration": {
                                    "type": "env",
                                    "key": "RELIABLY_AUTOPAUSE_ROLLBACKS_DURATION",  # noqa: E501
                                },
                            },
                        }
                    },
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


def get_value_from_environment(
    key: str, env: environment.schemas.Environment
) -> str | None:
    for v in env.envvars.__root__:
        if v.var_name == key:
            return v.value

    return None


def remove_default_nones(control: Dict[str, Any]) -> Dict[str, Any]:
    for arg in control["provider"].get("arguments", {}).values():
        clean_nones(arg)

    return control


def clean_nones(d: Dict[str, Any]) -> None:
    for arg in d.values():
        if isinstance(arg, dict):
            if "default" in arg:
                if arg["default"] is None:
                    arg.pop("default", None)
            else:
                clean_nones(arg)
