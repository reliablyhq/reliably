import io
import logging
from typing import Any, Dict, List, Literal, cast

import orjson
from ruamel.yaml import YAML
from starlette.requests import Request

from app import deployment, environment, experiment, integration
from app.database import SessionLocal

from .. import errors, schemas

__all__ = [
    "get_deployment_from_plan",
    "get_experiment",
    "get_experiment_direct_url",
    "get_environment_from_plan",
    "get_integrations_from_plan",
    "create_controls_from_integrations",
    "get_integrations_as_a_settings_representation",
]
logger = logging.getLogger(__name__)


async def get_experiment(plan: schemas.Plan) -> Dict[str, Any]:  # noqa
    exp_id = plan.definition.experiments[0]

    async with SessionLocal() as db:
        x = await experiment.crud.get_experiment(db, exp_id)
        if not x:
            raise errors.PlanFailedError(
                str(plan.id), f"Experiment {exp_id} could not be found"
            )

        return cast(Dict, x.definition)


def get_experiment_direct_url(
    plan: schemas.Plan, org_id: str, request: Request
) -> str:
    exp_id = plan.definition.experiments[0]
    return request.url_for(
        "get_raw_experiment", exp_id=str(exp_id), org_id=org_id
    )


async def get_deployment_from_plan(
    plan: schemas.Plan,
) -> deployment.schemas.Deployment:  # noqa
    async with SessionLocal() as db:
        dep = await deployment.crud.get_deployment(
            db, plan.definition.deployment.deployment_id
        )
        if not dep:  # noqa
            raise deployment.errors.DeploymentNotFoundError()

        return deployment.schemas.Deployment.from_orm(dep)


async def get_environment_from_plan(
    plan: schemas.Plan,
) -> environment.schemas.Environment | None:  # noqa
    if not plan.definition.environment:
        return None

    if plan.definition.environment.provider == "reliably_cloud":
        if not plan.definition.environment.id:
            return None

    async with SessionLocal() as db:
        env = await environment.crud.get_environment(
            db, plan.definition.environment.id  # type: ignore
        )
        if not env:  # noqa
            raise environment.errors.EnvironmentNotFoundError()

        return environment.schemas.Environment.from_orm(env)


async def get_integrations_from_plan(
    plan: schemas.Plan,
) -> List[integration.schemas.IntegrationFull]:  # noqa
    if not plan.definition.integrations:
        return []

    async with SessionLocal() as db:
        integrations = await integration.crud.get_many_integrations(
            db, plan.org_id, plan.definition.integrations  # type: ignore
        )

        results = []
        for i in integrations:
            e = await environment.crud.get_environment(
                db, i.environment_id  # type: ignore
            )
            if not e:
                logger.warning(
                    f"Integration {str(i.id)} uses an environment that is "
                    f"missing: {str(i.environment_id)}"
                )
                continue

            results.append(
                integration.schemas.IntegrationFull(
                    id=i.id,
                    name=i.name,
                    provider=i.provider,
                    environment=environment.schemas.Environment.from_orm(e),
                )
            )

        return results


def create_controls_from_integrations(
    integrations: List[integration.schemas.IntegrationFull],
) -> Dict[Literal["controls"], List[Dict[str, Any]]]:
    controls = []

    for intg in integrations:
        match intg.provider:  # noqa
            case "slack":
                controls.append(
                    {
                        "name": "reliably-integration-slack",
                        "provider": {
                            "type": "python",
                            "module": "chaosslack.control",
                            "secrets": ["reliably-integration-slack"],
                            "arguments": {
                                "channel": "${reliably_integration_slack_channel}"  # noqa: E501
                            },
                        },
                    }
                )
            case "opentelemetry":
                controls.append(
                    {
                        "name": "reliably-integration-opentelemetry",
                        "provider": {
                            "type": "python",
                            "module": "chaostracing.oltp",
                        },
                    }
                )

    return {"controls": controls}


def get_integrations_as_a_settings_representation(
    integrations: List[integration.schemas.IntegrationFull],
) -> str:
    controls = create_controls_from_integrations(integrations)

    yaml = YAML()
    yaml.default_flow_style = False

    with io.StringIO() as s:
        yaml.dump(controls, s)
        return s.getvalue()


def create_var_file_from_integrations(
    integrations: List[integration.schemas.IntegrationFull],
) -> bytes:
    var_info: Dict[str, Any] = {"configuration": {}, "secrets": {}}

    for intg in integrations:
        match intg.provider:  # noqa
            case "slack":
                token = get_value_from_secrets(intg, "slack-token")
                var_info["secrets"]["reliably-integration-slack"] = {
                    "token": token
                }

                channel = get_value_from_secrets(intg, "channel")
                cfg = var_info["configuration"]
                cfg["reliably_integration_slack_channel"] = channel

    return orjson.dumps(var_info, option=orjson.OPT_INDENT_2)


def get_value_from_secrets(
    intg: integration.schemas.IntegrationFull,
    key: str,
    default: str = "",
) -> str:
    for s in intg.environment.secrets.__root__:
        if s.key == key:
            return s.value.get_secret_value()

    return default
