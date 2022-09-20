import pytest
import ujson
from async_asgi_testclient import TestClient
from faker import Faker


@pytest.mark.anyio
async def test_create_execution(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/experiments",
        headers=headers,
        json={"definition": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201
    x = response.json()

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/experiments/{x['id']}/executions",  # noqa
        headers=headers,
        json={"result": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201
    exec = response.json()
    assert "id" in exec
    assert exec["org_id"] == str(authed_org.id)

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/experiments/{x['id']}/executions",  # noqa
        headers=headers,
        json={"result": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 200
    execs = response.json()
    assert execs["count"] == 1
    assert len(execs["items"]) == 1


@pytest.mark.anyio
async def test_delete_execution(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/experiments",
        headers=headers,
        json={"definition": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201
    x = response.json()

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/experiments/{x['id']}/executions",  # noqa
        headers=headers,
        json={"result": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201
    exec = response.json()
    assert "id" in exec
    assert exec["org_id"] == str(authed_org.id)

    response = await client.delete(
        f"/api/v1/organization/{str(authed_org.id)}/experiments/{x['id']}/executions/{exec['id']}",  # noqa
        headers=headers,
    )
    assert response.status_code == 200

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/experiments/{x['id']}/executions/{exec['id']}",  # noqa
        headers=headers,
    )
    assert response.status_code == 404


@pytest.mark.anyio
async def test_cannot_get_execution_from_another_org(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    name = fake.company()
    response = await client.post(
        "/api/v1/organization", json={"name": name}, headers=headers
    )
    assert response.status_code == 201
    org = response.json()

    response = await client.post(
        f"/api/v1/organization/{org['id']}/experiments",
        headers=headers,
        json={"definition": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201
    x = response.json()

    response = await client.post(
        f"/api/v1/organization/{org['id']}/experiments/{x['id']}/executions",
        headers=headers,
        json={"result": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201
    exec = response.json()

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/experiments/{x['id']}/executions/{exec['id']}",  # noqa
        headers=headers,
    )
    assert response.status_code == 404

    response = await client.get(
        f"/api/v1/organization/{org['id']}/experiments/{x['id']}/executions/{exec['id']}",  # noqa
        headers=headers,
    )
    assert response.status_code == 200


@pytest.mark.anyio
async def test_cannot_delete_execution_from_another_org(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    name = fake.company()
    response = await client.post(
        "/api/v1/organization", json={"name": name}, headers=headers
    )
    assert response.status_code == 201
    org = response.json()

    response = await client.post(
        f"/api/v1/organization/{org['id']}/experiments",
        headers=headers,
        json={"definition": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201
    x = response.json()

    response = await client.post(
        f"/api/v1/organization/{org['id']}/experiments/{x['id']}/executions",
        headers=headers,
        json={"result": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201
    exec = response.json()

    response = await client.delete(
        f"/api/v1/organization/{str(authed_org.id)}/experiments/{x['id']}/executions/{exec['id']}",  # noqa
        headers=headers,
    )
    assert response.status_code == 404

    response = await client.delete(
        f"/api/v1/organization/{org['id']}/experiments/{x['id']}/executions/{exec['id']}",  # noqa
        headers=headers,
    )
    assert response.status_code == 200


@pytest.mark.anyio
async def test_list_executions_from_org(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    name = fake.company()
    response = await client.post(
        "/api/v1/organization", json={"name": name}, headers=headers
    )
    assert response.status_code == 201
    org = response.json()

    response = await client.post(
        f"/api/v1/organization/{org['id']}/experiments",
        headers=headers,
        json={"definition": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201
    x = response.json()

    response = await client.post(
        f"/api/v1/organization/{org['id']}/experiments/{x['id']}/executions",
        headers=headers,
        json={"result": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201
    exec = response.json()

    response = await client.get(
        f"/api/v1/organization/{org['id']}/executions",
        headers=headers,
    )
    assert response.status_code == 200
    execs = response.json()

    assert execs["count"] == 1
    assert len(execs["items"]) == 1
    assert execs["items"][0]["id"] == exec["id"]


@pytest.mark.anyio
async def test_paginate_executions_from_org(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    name = fake.company()
    response = await client.post(
        "/api/v1/organization", json={"name": name}, headers=headers
    )
    assert response.status_code == 201
    org = response.json()

    response = await client.post(
        f"/api/v1/organization/{org['id']}/experiments",
        headers=headers,
        json={"definition": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201
    x = response.json()

    response = await client.post(
        f"/api/v1/organization/{org['id']}/experiments/{x['id']}/executions",
        headers=headers,
        json={"result": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201

    response = await client.post(
        f"/api/v1/organization/{org['id']}/experiments/{x['id']}/executions",
        headers=headers,
        json={"result": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201

    response = await client.post(
        f"/api/v1/organization/{org['id']}/experiments/{x['id']}/executions",
        headers=headers,
        json={"result": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201

    response = await client.post(
        f"/api/v1/organization/{org['id']}/experiments/{x['id']}/executions",
        headers=headers,
        json={"result": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201

    response = await client.get(
        f"/api/v1/organization/{org['id']}/executions",
        headers=headers,
        query_string={"limit": 1},
    )
    assert response.status_code == 200, response.json()
    executions = response.json()

    assert executions["count"] == 4
    assert len(executions["items"]) == 1

    response = await client.get(
        f"/api/v1/organization/{org['id']}/executions?page=2",
        headers=headers,
    )
    assert response.status_code == 200
    executions = response.json()

    assert executions["count"] == 4
    assert len(executions["items"]) == 3


@pytest.mark.anyio
async def test_execution_page_must_be_positive_or_zero(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/executions?page=-1",
        headers=headers,
    )
    assert response.status_code == 422


@pytest.mark.anyio
async def test_execution_limit_must_be_positive_or_zero(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/executions?limit=-1",
        headers=headers,
    )
    assert response.status_code == 422


@pytest.mark.anyio
async def test_execution_limit_cannot_be_greater_than_10(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/executions?limit=20",
        headers=headers,
    )
    assert response.status_code == 422


@pytest.mark.anyio
async def test_list_executions_from_plan(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/experiments",
        headers=headers,
        json={"definition": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201
    exp_id = response.json()["id"]

    name = fake.company()
    response = await client.post(
        "/api/v1/organization", json={"name": name}, headers=headers
    )
    assert response.status_code == 201
    org = response.json()

    env_name = fake.name()
    response = await client.post(
        f"/api/v1/organization/{org['id']}/deployments",
        headers=headers,
        json={
            "name": env_name,
            "definition": {"type": "noop"},
        },
    )
    assert response.status_code == 201
    dep_id = response.json()["id"]

    response = await client.post(
        f"/api/v1/organization/{org['id']}/plans",
        headers=headers,
        json={
            "environment": {"type": "github", "name": env_name},
            "deployment": {"deployment_id": dep_id},
            "schedule": {"type": "now"},
            "experiments": [exp_id],
        },
    )
    assert response.status_code == 201
    plan = response.json()
    plan_id = plan["id"]

    response = await client.post(
        f"/api/v1/organization/{org['id']}/experiments",
        headers=headers,
        json={"definition": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201
    x = response.json()

    response = await client.post(
        f"/api/v1/organization/{org['id']}/experiments/{x['id']}/executions",
        headers=headers,
        json={
            "plan_id": plan_id,
            "result": ujson.dumps({"title": "hello world"}),
        },
    )
    assert response.status_code == 201
    exec = response.json()

    response = await client.get(
        f"/api/v1/organization/{org['id']}/executions",
        headers=headers,
    )
    assert response.status_code == 200
    execs = response.json()

    assert execs["count"] == 1
    assert len(execs["items"]) == 1
    assert execs["items"][0]["id"] == exec["id"]
    assert execs["items"][0]["plan_id"] == plan_id


@pytest.mark.anyio
async def test_paginate_executions_from_plan(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/experiments",
        headers=headers,
        json={"definition": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201
    exp_id = response.json()["id"]

    name = fake.company()
    response = await client.post(
        "/api/v1/organization", json={"name": name}, headers=headers
    )
    assert response.status_code == 201
    org = response.json()

    env_name = fake.name()
    response = await client.post(
        f"/api/v1/organization/{org['id']}/deployments",
        headers=headers,
        json={
            "name": env_name,
            "definition": {"type": "noop"},
        },
    )
    assert response.status_code == 201
    dep_id = response.json()["id"]

    response = await client.post(
        f"/api/v1/organization/{org['id']}/plans",
        headers=headers,
        json={
            "environment": {"type": "github", "name": env_name},
            "deployment": {"deployment_id": dep_id},
            "schedule": {"type": "now"},
            "experiments": [exp_id],
        },
    )
    assert response.status_code == 201
    plan = response.json()
    plan_id = plan["id"]

    response = await client.post(
        f"/api/v1/organization/{org['id']}/experiments",
        headers=headers,
        json={"definition": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201
    x = response.json()

    response = await client.post(
        f"/api/v1/organization/{org['id']}/experiments/{x['id']}/executions",
        headers=headers,
        json={
            "plan_id": plan_id,
            "result": ujson.dumps({"title": "hello world"}),
        },
    )
    assert response.status_code == 201

    response = await client.post(
        f"/api/v1/organization/{org['id']}/experiments/{x['id']}/executions",
        headers=headers,
        json={
            "plan_id": plan_id,
            "result": ujson.dumps({"title": "hello world"}),
        },
    )
    assert response.status_code == 201

    response = await client.post(
        f"/api/v1/organization/{org['id']}/experiments/{x['id']}/executions",
        headers=headers,
        json={
            "plan_id": plan_id,
            "result": ujson.dumps({"title": "hello world"}),
        },
    )
    assert response.status_code == 201

    response = await client.post(
        f"/api/v1/organization/{org['id']}/experiments/{x['id']}/executions",
        headers=headers,
        json={
            "plan_id": plan_id,
            "result": ujson.dumps({"title": "hello world"}),
        },
    )
    assert response.status_code == 201

    response = await client.get(
        f"/api/v1/organization/{org['id']}/plans/{plan_id}/executions",
        headers=headers,
        query_string={"limit": 1},
    )
    assert response.status_code == 200, response.json()
    executions = response.json()

    assert executions["count"] == 4
    assert len(executions["items"]) == 1

    response = await client.get(
        f"/api/v1/organization/{org['id']}/plans/{plan_id}/executions?page=2",
        headers=headers,
    )
    assert response.status_code == 200
    executions = response.json()

    assert executions["count"] == 4
    assert len(executions["items"]) == 3


@pytest.mark.anyio
async def test_execution_page_must_be_positive_or_zero_for_plan(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/experiments",
        headers=headers,
        json={"definition": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201
    exp_id = response.json()["id"]

    env_name = fake.name()
    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/deployments",
        headers=headers,
        json={
            "name": env_name,
            "definition": {"type": "noop"},
        },
    )
    assert response.status_code == 201
    dep_id = response.json()["id"]

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/plans",
        headers=headers,
        json={
            "environment": {"type": "github", "name": env_name},
            "deployment": {"deployment_id": dep_id},
            "schedule": {"type": "now"},
            "experiments": [exp_id],
        },
    )
    assert response.status_code == 201
    plan = response.json()
    plan_id = plan["id"]

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/plans/{plan_id}/executions?page=-1",  # noqa
        headers=headers,
    )
    assert response.status_code == 422


@pytest.mark.anyio
async def test_execution_limit_must_be_positive_or_zero_for_plan(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/experiments",
        headers=headers,
        json={"definition": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201
    exp_id = response.json()["id"]

    env_name = fake.name()
    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/deployments",
        headers=headers,
        json={
            "name": env_name,
            "definition": {"type": "noop"},
        },
    )
    assert response.status_code == 201
    dep_id = response.json()["id"]

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/plans",
        headers=headers,
        json={
            "environment": {"type": "github", "name": env_name},
            "deployment": {"deployment_id": dep_id},
            "schedule": {"type": "now"},
            "experiments": [exp_id],
        },
    )
    assert response.status_code == 201
    plan = response.json()
    plan_id = plan["id"]

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/plans/{plan_id}/executions?limit=-1",  # noqa
        headers=headers,
    )
    assert response.status_code == 422


@pytest.mark.anyio
async def test_execution_limit_cannot_be_greater_than_10_for_plan(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/experiments",
        headers=headers,
        json={"definition": ujson.dumps({"title": "hello world"})},
    )
    assert response.status_code == 201
    exp_id = response.json()["id"]

    env_name = fake.name()
    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/deployments",
        headers=headers,
        json={
            "name": env_name,
            "definition": {"type": "noop"},
        },
    )
    assert response.status_code == 201
    dep_id = response.json()["id"]

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/plans",
        headers=headers,
        json={
            "environment": {"type": "github", "name": env_name},
            "deployment": {"deployment_id": dep_id},
            "schedule": {"type": "now"},
            "experiments": [exp_id],
        },
    )
    assert response.status_code == 201
    plan = response.json()
    plan_id = plan["id"]

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/plans/{plan_id}/executions?limit=20",  # noqa
        headers=headers,
    )
    assert response.status_code == 422
