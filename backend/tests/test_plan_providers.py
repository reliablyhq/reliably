import uuid
from datetime import datetime
from unittest.mock import AsyncMock, Mock, patch

import pytest
from starlette.requests import Request

from app import deployment, plan
from app.plan import providers


@pytest.mark.anyio
@patch("app.plan.providers.github", autospec=True)
async def test_schedule_github_plan(github: Mock) -> None:
    d = deployment.schemas.Deployment(
        id=uuid.uuid4(),
        created_date=datetime.utcnow(),
        org_id=uuid.uuid4(),
        name="hello",
        definition=deployment.schemas.DeploymentGitHubDefinition.parse_obj(
            dict(
                repo="https://github.com/my/repo", name="my env", token="secret"
            )
        ),
    )

    plan_id = uuid.uuid4()
    p = plan.schemas.Plan(
        id=plan_id,
        created_date=datetime.utcnow(),
        ref="myref",
        status=plan.schemas.PlanStatus.creating,
        definition=plan.schemas.PlanBase(
            environment=plan.schemas.PlanGitHubEnvironment(name="myenv"),
            deployment=plan.schemas.PlanDeployment(deployment_id=uuid.uuid4()),
            schedule=plan.schemas.PlanScheduleNow(),
            experiments=[str(uuid.uuid4())],
        ),
    )

    ep = AsyncMock()
    github.execute_plan = ep

    with patch(
        "app.plan.providers.get_deployment_from_plan", new_callable=AsyncMock
    ) as f:
        f.return_value = d
        await providers.schedule_plan(p, Request(scope={"type": "http"}))
        ep.assert_awaited_once()


@pytest.mark.anyio
@patch("app.plan.providers.noop", autospec=True)
async def test_schedule_noop_plan(noop: Mock) -> None:
    d = deployment.schemas.Deployment(
        id=uuid.uuid4(),
        created_date=datetime.utcnow(),
        org_id=uuid.uuid4(),
        name="hello",
        definition=deployment.schemas.DeploymentNoopDefinition(),
    )

    plan_id = uuid.uuid4()
    p = plan.schemas.Plan(
        id=plan_id,
        created_date=datetime.utcnow(),
        ref="myref",
        status=plan.schemas.PlanStatus.creating,
        definition=plan.schemas.PlanBase(
            environment=plan.schemas.PlanGitHubEnvironment(name="myenv"),
            deployment=plan.schemas.PlanDeployment(deployment_id=uuid.uuid4()),
            schedule=plan.schemas.PlanScheduleNow(),
            experiments=[str(uuid.uuid4())],
        ),
    )

    ep = AsyncMock()
    noop.execute_plan = ep

    with patch(
        "app.plan.providers.get_deployment_from_plan", new_callable=AsyncMock
    ) as f:
        f.return_value = d
        await providers.schedule_plan(p, Request(scope={"type": "http"}))
        ep.assert_awaited_once()
