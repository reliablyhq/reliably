import uuid
from datetime import datetime
import hashlib

import docker
import pytest
import respx
import ujson
from docker.errors import NotFound
from httpx import Response

from reliably_app import agent, deployment, environment, experiment, integration, organization, plan
from reliably_app.database import SessionLocal
from reliably_app.plan.errors import PlanFailedError
from reliably_app.plan.providers import container
from reliably_app.task import get_org_id_hash_prefix


@pytest.mark.anyio
async def test_container_execute_plan(stack_ready, application):
    async with SessionLocal() as db:
        oc = organization.schemas.OrganizationCreate(name="hello")
        org = await organization.crud.create_org(db, oc)
        assert org.id is not None
    org_id = str(org.id)
    prefix = get_org_id_hash_prefix(org_id)

    d = deployment.schemas.DeploymentCreate(
        name="hello",
        definition=deployment.schemas.DeploymentContainerDefinition.parse_obj(  # noqa
            dict(
                image="ubuntu:rolling",
                volumes={
                    "/tmp/a": {
                        "bind": "/tmp/b",
                    }
                }
            )
        ),
    )

    async with SessionLocal() as db:
        dep = await deployment.crud.create_deployment(db, org.id, d)
        assert dep.id is not None

    dc = experiment.schemas.ExperimentCreate(
        definition=ujson.dumps({"title": "hello world"})
    )

    async with SessionLocal() as db:
        exp = await experiment.crud.create_experiment(db, org.id, dc)
        assert exp.id is not None

    e = environment.schemas.EnvironmentCreate(
        name="my-env",
        envvars=environment.schemas.EnvironmentVars(
            __root__=[{"var_name": "MY_VAR", "value": "hi"}]
        ),
        secrets=environment.schemas.EnvironmentSecrets(
            __root__=[{"var_name": "MY_VAR", "value": "hi", "key": "blah"}]
        )
    )
    async with SessionLocal() as db:
        env = await environment.crud.create_environment(db, org.id, e)
        assert env.id is not None

    ei = environment.schemas.EnvironmentCreate(
        name="my-integration-env",
        envvars=[],
        secrets=environment.schemas.EnvironmentSecrets(
            __root__=[{"var_name": "MY_SEC_VAR", "value": "hey", "key": "boom"}]
        )
    )
    async with SessionLocal() as db:
        envint = await environment.crud.create_environment(db, org.id, ei)
        assert envint.id is not None

    i = integration.schemas.IntegrationCreate(
        name="slack",
        provider="slack",
        environment=ei
    )
    async with SessionLocal() as db:
        intg = await integration.crud.create_integration(db, org.id, i, envint.id)
        assert intg.id is not None

    plan_id = uuid.uuid4()
    p = plan.schemas.Plan(
        id=plan_id,
        org_id=org_id,
        created_date=datetime.utcnow(),
        ref="myref",
        status=plan.schemas.PlanStatus.creating,
        definition=plan.schemas.PlanBase(
            environment=plan.schemas.PlanReliablyEnvironment(id=str(env.id)),
            deployment=plan.schemas.PlanDeployment(deployment_id=str(dep.id)),
            schedule=plan.schemas.PlanScheduleNow(),
            experiments=[str(exp.id)],
        ),
    )

    user_id = str(uuid.uuid4())
    async with SessionLocal() as db:
        agt = await agent.crud.create_user_agent(org, user_id, True)
        assert agt.id is not None

    secret_name = f"{prefix}_RAT_{str(plan_id)}"

    await container.execute_plan(
        p,
        d,
        environment.schemas.Environment.from_orm(env),
        [
            integration.schemas.IntegrationFull(
                id=str(intg.id),
                org_id=org_id,
                name=i.name,
                provider=i.provider,
                environment=environment.schemas.Environment.from_orm(
                    envint
                )
            )
        ],
        org.id,
        user_id,
    )

    client = docker.from_env()
    try:
        client.containers.get(str(plan_id))
    except NotFound:
        pytest.fail("Container should have been created")

    await container.delete_plan(
        p,
        d,
        environment.schemas.Environment.from_orm(env)
    )

    with pytest.raises(NotFound):
        client.containers.get(str(plan_id))


@pytest.mark.anyio
async def test_execute_plan_with_error(stack_ready, application):
    d = deployment.schemas.DeploymentCreate(
        name="hello",
        definition=deployment.schemas.DeploymentReliablyCloudDefinition.parse_obj(  # noqa
            dict(
                location="europe-west-1",
            )
        ),
    )

    dc = experiment.schemas.ExperimentCreate(
        definition=ujson.dumps({"title": "hello world"})
    )

    async with SessionLocal() as db:
        oc = organization.schemas.OrganizationCreate(name="hello")
        org = await organization.crud.create_org(db, oc)
        assert org.id is not None
    org_id = str(org.id)
    prefix = get_org_id_hash_prefix(org_id)

    async with SessionLocal() as db:
        exp = await experiment.crud.create_experiment(db, org.id, dc)
        assert exp.id is not None

    e = environment.schemas.EnvironmentCreate(
        name="my-env",
        envvars=environment.schemas.EnvironmentVars(
            __root__=[{"var_name": "MY_VAR", "value": "hi"}]
        ),
        secrets=environment.schemas.EnvironmentSecrets(
            __root__=[{"var_name": "MY_VAR", "value": "hi", "key": "blah"}]
        )
    )
    async with SessionLocal() as db:
        env = await environment.crud.create_environment(db, org.id, e)
        assert env.id is not None

    ei = environment.schemas.EnvironmentCreate(
        name="my-integration-env",
        envvars=[],
        secrets=environment.schemas.EnvironmentSecrets(
            __root__=[{"var_name": "MY_SEC_VAR", "value": "hey", "key": "boom"}]
        )
    )
    async with SessionLocal() as db:
        envint = await environment.crud.create_environment(db, org.id, ei)
        assert envint.id is not None

    i = integration.schemas.IntegrationCreate(
        name="slack",
        provider="slack",
        environment=ei
    )
    async with SessionLocal() as db:
        intg = await integration.crud.create_integration(db, org.id, i, envint.id)
        assert intg.id is not None

    plan_id = uuid.uuid4()
    p = plan.schemas.Plan(
        id=plan_id,
        org_id=org_id,
        created_date=datetime.utcnow(),
        ref="myref",
        status=plan.schemas.PlanStatus.creating,
        definition=plan.schemas.PlanBase(
            environment=plan.schemas.PlanReliablyEnvironment(id=str(env.id)),
            deployment=plan.schemas.PlanDeployment(deployment_id=uuid.uuid4()),
            schedule=plan.schemas.PlanScheduleNow(),
            experiments=[str(exp.id)],
        ),
    )

    user_id = str(uuid.uuid4())
    async with SessionLocal() as db:
        agt = await agent.crud.create_user_agent(org, user_id, True)
        assert agt.id is not None

    secret_name = f"{prefix}_RAT_{str(plan_id)}"

    with respx.mock() as respx_mock:
        respx_mock.post(
            "https://europe-west-1-run.googleapis.com/apis/run.googleapis.com/v1/namespaces/my-project/jobs?alt=json"  # noqa
        ).mock(return_value=Response(400, json={}))

        respx_mock.post(
            f"https://secretmanager.googleapis.com/v1/projects/my-project/secrets?secretId={secret_name}",  # noqa
        ).mock(return_value=Response(200, json={}))

        respx_mock.post(
            f"https://secretmanager.googleapis.com/v1/projects/my-project/secrets/{secret_name}:addVersion",  # noqa
        ).mock(return_value=Response(200, json={}))

        respx_mock.get(
            "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token"  # noqa
        ).mock(return_value=Response(200, json={"access_token": "abc"}))

        respx_mock.get(
            "http://metadata.google.internal/computeMetadata/v1/project/project-id"  # noqa
        ).mock(return_value=Response(200, text="my-project"))

        with pytest.raises(PlanFailedError):
            await rbly.execute_plan(
                p,
                d,
                environment.schemas.Environment.from_orm(env),
                [
                    integration.schemas.IntegrationFull(
                        id=str(intg.id),
                        org_id=org_id,
                        name=i.name,
                        provider=i.provider,
                        environment=environment.schemas.Environment.from_orm(
                            envint
                        )
                    )
                ],
                org.id,
                user_id,
                Request(
                    scope={
                        "type": "http",
                        "headers": [],
                        "router": application.router,
                    }
                ),
            )


@pytest.mark.anyio
async def test_reliably_delete_plan(stack_ready, application):
    d = deployment.schemas.DeploymentCreate(
        name="hello",
        definition=deployment.schemas.DeploymentReliablyCloudDefinition.parse_obj(  # noqa
            dict(
                location="europe-west-1",
            )
        ),
    )

    async with SessionLocal() as db:
        oc = organization.schemas.OrganizationCreate(name="hello")
        org = await organization.crud.create_org(db, oc)
        assert org.id is not None
    org_id = str(org.id)
    prefix = get_org_id_hash_prefix(org_id)

    dc = experiment.schemas.ExperimentCreate(
        definition=ujson.dumps({"title": "hello world"})
    )

    async with SessionLocal() as db:
        exp = await experiment.crud.create_experiment(db, org.id, dc)
        assert exp.id is not None

    e = environment.schemas.EnvironmentCreate(
        name="my-env",
        envvars=environment.schemas.EnvironmentVars(
            __root__=[{"var_name": "MY_VAR", "value": "hi"}]
        ),
        secrets=environment.schemas.EnvironmentSecrets(
            __root__=[{"var_name": "MY_VAR", "value": "hi", "key": "blah"}]
        )
    )
    async with SessionLocal() as db:
        env = await environment.crud.create_environment(db, org.id, e)
        assert env.id is not None

    plan_id = uuid.uuid4()
    p = plan.schemas.Plan(
        id=plan_id,
        org_id=org_id,
        created_date=datetime.utcnow(),
        ref="myref",
        status=plan.schemas.PlanStatus.creating,
        definition=plan.schemas.PlanBase(
            environment=plan.schemas.PlanReliablyEnvironment(id=str(env.id)),
            deployment=plan.schemas.PlanDeployment(deployment_id=uuid.uuid4()),
            schedule=plan.schemas.PlanScheduleNow(),
            experiments=[str(exp.id)],
        ),
    )

    user_id = str(uuid.uuid4())
    async with SessionLocal() as db:
        agt = await agent.crud.create_user_agent(org, user_id, True)
        assert agt.id is not None


    with respx.mock() as respx_mock:
        respx_mock.delete(
            f"https://europe-west-1-run.googleapis.com/apis/run.googleapis.com/v1/namespaces/my-project/jobs/plan-{plan_id}"  # noqa
        ).mock(return_value=Response(200, json={}))

        respx_mock.delete(
            f"https://secretmanager.googleapis.com/v1/projects/my-project/secrets/{prefix}_RAT_{plan_id}"  # noqa
        ).mock(return_value=Response(200, json={}))

        respx_mock.get(
            "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token"  # noqa
        ).mock(return_value=Response(200, json={"access_token": "abc"}))

        respx_mock.get(
            "http://metadata.google.internal/computeMetadata/v1/project/project-id"  # noqa
        ).mock(return_value=Response(200, text="my-project"))

        await rbly.delete_plan(p, d, environment.schemas.Environment.from_orm(env))
