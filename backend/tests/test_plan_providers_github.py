import uuid
from datetime import datetime

import pytest
import respx
import ujson
from httpx import AsyncClient, Response

from app import deployment, experiment, plan
from app.database import SessionLocal
from app.plan.providers import github

BASE_URL = "https://api.github.com"


@pytest.mark.anyio
async def test_make_tree():
    with respx.mock(base_url=BASE_URL) as respx_mock:
        async with AsyncClient(base_url=BASE_URL) as client:
            respx_mock.post("/repos/my/repo/git/trees").mock(
                return_value=Response(200, json={"sha": "xyz"})
            )

            assert (
                await github.make_tree(
                    client,
                    "my",
                    "repo",
                    "abc",
                    "def",
                    "myenv",
                    '{"ref": "{ref}"}',
                )
                == "xyz"
            )


@pytest.mark.anyio
async def test_make_tree_triggers_errors():
    with respx.mock(base_url=BASE_URL) as respx_mock:
        async with AsyncClient(base_url=BASE_URL) as client:
            respx_mock.post("/repos/my/repo/git/trees").mock(
                return_value=Response(400, json={"message": "booo"})
            )

            with pytest.raises(RuntimeError) as x:
                await github.make_tree(
                    client,
                    "my",
                    "repo",
                    "abc",
                    "def",
                    "myenv",
                    '{"ref": "{ref}"}',
                )
            assert "failed to create a git tree on repository" in str(x.value)


@pytest.mark.anyio
async def test_get_last_sha():
    with respx.mock(base_url=BASE_URL) as respx_mock:
        async with AsyncClient(base_url=BASE_URL) as client:
            respx_mock.get("/repos/my/repo/git/refs/heads/main").mock(
                return_value=Response(200, json={"object": {"sha": "xyz"}})
            )

            assert await github.get_last_sha(client, "my", "repo") == "xyz"


@pytest.mark.anyio
async def test_get_last_sha_errors():
    with respx.mock(base_url=BASE_URL) as respx_mock:
        async with AsyncClient(base_url=BASE_URL) as client:
            respx_mock.get("/repos/my/repo/git/refs/heads/main").mock(
                return_value=Response(400, json={"object": {"sha": "xyz"}})
            )

            with pytest.raises(RuntimeError) as x:
                await github.get_last_sha(client, "my", "repo")
            assert "failed to get latest sha on repository" in str(x.value)


@pytest.mark.anyio
async def test_make_commit():
    with respx.mock(base_url=BASE_URL) as respx_mock:
        async with AsyncClient(base_url=BASE_URL) as client:
            respx_mock.post("/repos/my/repo/git/trees").mock(
                return_value=Response(200, json={"sha": "xyz"})
            )
            respx_mock.post("/repos/my/repo/git/commits").mock(
                return_value=Response(200, json={"sha": "yui"})
            )
            respx_mock.get("/repos/my/repo/git/refs/heads/main").mock(
                return_value=Response(200, json={"object": {"sha": "xyz"}})
            )

            assert (
                await github.make_commit(
                    client, "my", "repo", "abc", "myenv", '{"ref": "{ref}"}'
                )
                == "yui"
            )


@pytest.mark.anyio
async def test_make_commit_errors():
    with respx.mock(base_url=BASE_URL) as respx_mock:
        async with AsyncClient(base_url=BASE_URL) as client:
            respx_mock.post("/repos/my/repo/git/trees").mock(
                return_value=Response(200, json={"sha": "xyz"})
            )
            respx_mock.post("/repos/my/repo/git/commits").mock(
                return_value=Response(400, json={"message": "booo"})
            )
            respx_mock.get("/repos/my/repo/git/refs/heads/main").mock(
                return_value=Response(200, json={"object": {"sha": "xyz"}})
            )

            with pytest.raises(RuntimeError) as x:
                await github.make_commit(
                    client, "my", "repo", "abc", "myenv", '{"ref": "{ref}"}'
                )
            assert "failed to create commit on repository" in str(x.value)


@pytest.mark.anyio
async def test_push():
    with respx.mock(base_url=BASE_URL) as respx_mock:
        async with AsyncClient(base_url=BASE_URL) as client:
            respx_mock.post("/repos/my/repo/git/trees").mock(
                return_value=Response(200, json={"sha": "xyz"})
            )
            respx_mock.post("/repos/my/repo/git/commits").mock(
                return_value=Response(200, json={"sha": "yui"})
            )
            respx_mock.post("/repos/my/repo/git/refs/heads/main").mock(
                return_value=Response(200)
            )
            respx_mock.get("/repos/my/repo/git/refs/heads/main").mock(
                return_value=Response(200, json={"object": {"sha": "xyz"}})
            )

            try:
                await github.push(
                    client, "my", "repo", "abc", "myenv", '{"ref": "{ref}"}'
                )
            except RuntimeError:
                pytest.fail()


@pytest.mark.anyio
async def test_push_errors():
    with respx.mock(base_url=BASE_URL) as respx_mock:
        async with AsyncClient(base_url=BASE_URL) as client:
            respx_mock.post("/repos/my/repo/git/trees").mock(
                return_value=Response(200, json={"sha": "xyz"})
            )
            respx_mock.post("/repos/my/repo/git/commits").mock(
                return_value=Response(200, json={"sha": "yui"})
            )
            respx_mock.post("/repos/my/repo/git/refs/heads/main").mock(
                return_value=Response(400, json={"message": "booo"})
            )
            respx_mock.get("/repos/my/repo/git/refs/heads/main").mock(
                return_value=Response(200, json={"object": {"sha": "xyz"}})
            )

            with pytest.raises(RuntimeError) as x:
                await github.push(
                    client, "my", "repo", "abc", "myenv", '{"ref": "{ref}"}'
                )
            assert "failed to push commit on repository" in str(x.value)


def test_parse_repo_url():
    d = deployment.schemas.DeploymentCreate(
        name="hello",
        definition=deployment.schemas.DeploymentGitHubDefinition.parse_obj(
            dict(
                repo="https://github.com/my/repo", name="my env", token="secret"
            )
        ),
    )
    owner, repo, token, envname = github.get_github_info_from_deployment(d)
    assert owner == "my"
    assert repo == "repo"
    assert token == "secret"
    assert envname == "my env"


@pytest.mark.anyio
async def test_execute_plan(stack_ready):
    d = deployment.schemas.DeploymentCreate(
        name="hello",
        definition=deployment.schemas.DeploymentGitHubDefinition.parse_obj(
            dict(
                repo="https://github.com/my/repo", name="my env", token="secret"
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
            environment=plan.schemas.PlanGitHubEnvironment(name="myenv"),
            deployment=plan.schemas.PlanDeployment(deployment_id=uuid.uuid4()),
            schedule=plan.schemas.PlanScheduleNow(),
            experiments=[str(exp.id)],
        ),
    )

    dc = experiment.schemas.ExperimentCreate(
        definition=ujson.dumps({"title": "hello world"})
    )

    async with SessionLocal() as db:
        exp = await experiment.crud.create_experiment(db, str(uuid.uuid4()), dc)
        assert exp.id is not None

    with respx.mock(base_url=BASE_URL) as respx_mock:
        respx_mock.post("/repos/my/repo/git/trees").mock(
            return_value=Response(200, json={"sha": "xyz"})
        )
        respx_mock.post("/repos/my/repo/git/commits").mock(
            return_value=Response(200, json={"sha": "yui"})
        )
        respx_mock.get("/repos/my/repo/git/refs/heads/main").mock(
            return_value=Response(200, json={"object": {"sha": "xyz"}})
        )
        respx_mock.post("/repos/my/repo/git/refs/heads/main").mock(
            return_value=Response(200)
        )

        await github.execute_plan(p, d)


@pytest.mark.anyio
async def test_execute_plan_with_error(stack_ready):
    d = deployment.schemas.DeploymentCreate(
        name="hello",
        definition=deployment.schemas.DeploymentGitHubDefinition.parse_obj(
            dict(
                repo="https://github.com/my/repo", name="my env", token="secret"
            )
        ),
    )

    dc = experiment.schemas.ExperimentCreate(
        definition=ujson.dumps({"title": "hello world"})
    )

    async with SessionLocal() as db:
        exp = await experiment.crud.create_experiment(db, str(uuid.uuid4()), dc)
        assert exp.id is not None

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
            experiments=[str(exp.id)],
        ),
    )

    with respx.mock(base_url=BASE_URL) as respx_mock:
        respx_mock.post("/repos/my/repo/git/trees").mock(
            return_value=Response(200, json={"sha": "xyz"})
        )
        respx_mock.post("/repos/my/repo/git/commits").mock(
            return_value=Response(200, json={"sha": "yui"})
        )
        respx_mock.get("/repos/my/repo/git/refs/heads/main").mock(
            return_value=Response(200, json={"object": {"sha": "xyz"}})
        )
        respx_mock.post("/repos/my/repo/git/refs/heads/main").mock(
            return_value=Response(400, json={"message": "booo"})
        )

        with pytest.raises(plan.errors.PlanFailedError) as x:
            await github.execute_plan(p, d)
        assert x.value.plan_id == str(plan_id)


@pytest.mark.anyio
async def test_execute_plan_with_missing_experiment(stack_ready):
    d = deployment.schemas.DeploymentCreate(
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

    with pytest.raises(plan.errors.PlanFailedError) as x:
        await github.execute_plan(p, d)
    assert x.value.plan_id == str(plan_id)
