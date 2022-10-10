import uuid
from datetime import datetime

import pytest
import respx
import ujson
from httpx import Response
from starlette.requests import Request

from app import deployment, experiment, plan
from app.database import SessionLocal
from app.plan.errors import PlanFailedError
from app.plan.providers import gcp


@pytest.mark.anyio
async def test_gcp_cloud_run_execute_plan(stack_ready, application):
    d = deployment.schemas.DeploymentCreate(
        name="hello",
        definition=deployment.schemas.DeploymentGCPCloudRunDefinition.parse_obj(
            dict(
                access_token="secret",
                project_id="my-project",
                location="europe-west-1",
                service_acount_name="test@compute",
            )
        ),
    )

    dc = experiment.schemas.ExperimentCreate(
        definition=ujson.dumps({"title": "hello world"})
    )

    async with SessionLocal() as db:
        exp = await experiment.crud.create_experiment(db, str(uuid.uuid4()), dc)
        assert exp.id is not None

    p = plan.schemas.Plan(
        id=uuid.uuid4(),
        created_date=datetime.utcnow(),
        ref="myref",
        status=plan.schemas.PlanStatus.creating,
        definition=plan.schemas.PlanBase(
            environment=plan.schemas.PlanGCPEnvironment(),
            deployment=plan.schemas.PlanDeployment(deployment_id=uuid.uuid4()),
            schedule=plan.schemas.PlanScheduleNow(),
            experiments=[str(exp.id)],
        ),
    )

    dc = experiment.schemas.ExperimentCreate(
        definition=ujson.dumps({"title": "hello world"})
    )

    org_id = str(uuid.uuid4())
    async with SessionLocal() as db:
        exp = await experiment.crud.create_experiment(db, org_id, dc)
        assert exp.id is not None

    with respx.mock() as respx_mock:
        respx_mock.post(
            "https://europe-west-1-run.googleapis.com/apis/run.googleapis.com/v1/namespaces/my-project/jobs?alt=json"  # noqa
        ).mock(return_value=Response(200))

        await gcp.cloud_run_job.execute_plan(
            p,
            d,
            org_id,
            Request(
                scope={
                    "type": "http",
                    "headers": [],
                    "router": application.router,
                }
            ),
        )


@pytest.mark.anyio
async def test_execute_plan_with_error(stack_ready, application):
    d = deployment.schemas.DeploymentCreate(
        name="hello",
        definition=deployment.schemas.DeploymentGCPCloudRunDefinition.parse_obj(
            dict(
                access_token="secret",
                project_id="my-project",
                location="europe-west-1",
                service_acount_name="test@compute",
            )
        ),
    )

    dc = experiment.schemas.ExperimentCreate(
        definition=ujson.dumps({"title": "hello world"})
    )

    org_id = str(uuid.uuid4())
    async with SessionLocal() as db:
        exp = await experiment.crud.create_experiment(db, org_id, dc)
        assert exp.id is not None

    p = plan.schemas.Plan(
        id=uuid.uuid4(),
        created_date=datetime.utcnow(),
        ref="myref",
        status=plan.schemas.PlanStatus.creating,
        definition=plan.schemas.PlanBase(
            environment=plan.schemas.PlanGCPEnvironment(),
            deployment=plan.schemas.PlanDeployment(deployment_id=uuid.uuid4()),
            schedule=plan.schemas.PlanScheduleNow(),
            experiments=[str(exp.id)],
        ),
    )

    dc = experiment.schemas.ExperimentCreate(
        definition=ujson.dumps({"title": "hello world"})
    )

    org_id = str(uuid.uuid4())
    async with SessionLocal() as db:
        exp = await experiment.crud.create_experiment(db, org_id, dc)
        assert exp.id is not None

    with respx.mock() as respx_mock:
        respx_mock.post(
            "https://europe-west-1-run.googleapis.com/apis/run.googleapis.com/v1/namespaces/my-project/jobs?alt=json"  # noqa
        ).mock(return_value=Response(400, json={}))

        with pytest.raises(PlanFailedError):
            await gcp.cloud_run_job.execute_plan(
                p,
                d,
                org_id,
                Request(
                    scope={
                        "type": "http",
                        "headers": [],
                        "router": application.router,
                    }
                ),
            )
