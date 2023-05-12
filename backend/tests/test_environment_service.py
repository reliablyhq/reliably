import re
import uuid
from contextlib import contextmanager

import pytest
import respx
from faker import Faker
from httpx import AsyncClient, Response


@contextmanager
def mock_gcp_calls(with_delete: bool = False, assert_all_called: bool = True) -> None:
    with respx.mock(assert_all_called=assert_all_called) as respx_mock:

        respx_mock.get(
            "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token"  # noqa
        ).mock(return_value=Response(200, json={"access_token": "abc"}))

        respx_mock.get(
            "http://metadata.google.internal/computeMetadata/v1/project/project-id"  # noqa
        ).mock(return_value=Response(200, text="my-project"))

        respx_mock.post(
            url__startswith="https://secretmanager.googleapis.com/v1/projects/my-project/secrets?secretId=",  # noqa
        ).mock(return_value=Response(200, json={}))

        respx_mock.post(
            re.compile(
                r"https://secretmanager.googleapis.com/v1/projects/my-project/secrets/(?P<secret_name>.*):addVersion",  # noqa
            )
        ).mock(return_value=Response(200, json={}))

        if with_delete:
            respx_mock.delete(
                re.compile(
                    r"https://secretmanager.googleapis.com/v1/projects/my-project/secrets/(?P<secret_name>.*)",  # noqa
                )
            ).mock(return_value=Response(200, json={}))

        yield respx_mock


@pytest.mark.anyio
async def test_create_environment(
    client: AsyncClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    name = fake.name()

    with mock_gcp_calls():
        response = await client.post(
            f"/api/v1/organization/{str(authed_org.id)}/environments",
            headers=headers,
            json={
                "name": name,
                "envvars": [{"var_name": "MY_VAR", "value": "hi"}],
                "secrets": [{"var_name": "SEC", "value": "hello", "key": "mykey"}],
            },
        )
        assert response.status_code == 201
        env = response.json()
        assert "id" in env
        assert env["org_id"] == str(authed_org.id)


@pytest.mark.anyio
async def test_get_environment_return_secrets_in_plaintext(
    client: AsyncClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    name = fake.name()

    with mock_gcp_calls():
        response = await client.post(
            f"/api/v1/organization/{str(authed_org.id)}/environments",
            headers=headers,
            json={
                "name": name,
                "envvars": [{"var_name": "MY_VAR", "value": "hi"}],
                "secrets": [{"var_name": "SEC", "value": "hello", "key": "mykey"}],
            },
        )
        assert response.status_code == 201
        env = response.json()
        assert "id" in env
        assert env["org_id"] == str(authed_org.id)

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/environments/{env['id']}",
        headers=headers,
    )
    resp = response.json()
    assert resp["envvars"] == [{"var_name": "MY_VAR", "value": "hi"}]
    assert len(resp["secrets"]) == 1


@pytest.mark.anyio
async def test_delete_environment(
    client: AsyncClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    name = fake.name()

    with mock_gcp_calls(with_delete=True):
        response = await client.post(
            f"/api/v1/organization/{str(authed_org.id)}/environments",
            headers=headers,
            json={
                "name": name,
                "envvars": [{"var_name": "MY_VAR", "value": "hi"}],
                "secrets": [{"var_name": "SEC", "value": "hello", "key": "mykey"}],
            },
        )
        assert response.status_code == 201
        d = response.json()
        env_id = d["id"]

        response = await client.delete(
            f"/api/v1/organization/{str(authed_org.id)}/environments/{env_id}",
            headers=headers,
        )
        assert response.status_code == 200

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/environments/{env_id}",
        headers=headers,
    )
    assert response.status_code == 404


@pytest.mark.anyio
async def test_cannot_get_environment_from_another_org(
    client: AsyncClient, authed: None, mock_cloud_resources_creation: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    name = fake.company()
    with mock_cloud_resources_creation():
        response = await client.post(
            "/api/v1/organization", json={"name": name}, headers=headers
        )
        assert response.status_code == 201
        org = response.json()

    name = fake.name()

    with mock_gcp_calls(assert_all_called=False):
        response = await client.post(
            f"/api/v1/organization/{org['id']}/environments",
            headers=headers,
            json={
                "name": name,
                "envvars": [{"var_name": "MY_VAR", "value": "hi"}],
                "secrets": [{"var_name": "SEC", "value": "hello", "key": "mykey"}],
            },
        )
        assert response.status_code == 201
        d = response.json()
        env_id = d["id"]

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/environments/{env_id}",
        headers=headers,
    )
    assert response.status_code == 404

    response = await client.get(
        f"/api/v1/organization/{org['id']}/environments/{env_id}",
        headers=headers,
    )
    assert response.status_code == 200


@pytest.mark.anyio
async def test_cannot_delete_environment_from_another_org(
    client: AsyncClient, authed: None, mock_cloud_resources_creation: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    with mock_cloud_resources_creation():
        name = fake.company()
        response = await client.post(
            "/api/v1/organization", json={"name": name}, headers=headers
        )
        assert response.status_code == 201
        org = response.json()

    name = fake.name()

    with mock_gcp_calls(with_delete=True):
        response = await client.post(
            f"/api/v1/organization/{org['id']}/environments",
            headers=headers,
            json={
                "name": name,
                "envvars": [{"var_name": "MY_VAR", "value": "hi"}],
                "secrets": [{"var_name": "SEC", "value": "hello", "key": "mykey"}],
            },
        )
        assert response.status_code == 201
        d = response.json()
        env_id = d["id"]

        response = await client.delete(
            f"/api/v1/organization/{str(authed_org.id)}/environments/{env_id}",
            headers=headers,
        )
        assert response.status_code == 404

        response = await client.delete(
            f"/api/v1/organization/{org['id']}/environments/{env_id}",
            headers=headers,
        )
        assert response.status_code == 200


@pytest.mark.anyio
async def test_list_environments(
    client: AsyncClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    name = fake.name()

    with mock_gcp_calls():
        response = await client.post(
            f"/api/v1/organization/{str(authed_org.id)}/environments",
            headers=headers,
            json={
                "name": name,
                "envvars": [{"var_name": "MY_VAR", "value": "hi"}],
                "secrets": [{"var_name": "SEC", "value": "hello", "key": "mykey"}],
            },
        )
        assert response.status_code == 201
        d = response.json()

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/environments",
        headers=headers,
    )
    assert response.status_code == 200
    envs = response.json()

    assert envs["count"] == 1
    assert len(envs["items"]) == 1
    assert envs["items"][0]["id"] == d["id"]


@pytest.mark.anyio
async def test_paginate_environments(
    client: AsyncClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    name = fake.name()
    with mock_gcp_calls():
        response = await client.post(
            f"/api/v1/organization/{str(authed_org.id)}/environments",
            headers=headers,
            json={
                "name": name,
                "envvars": [{"var_name": "MY_VAR", "value": "hi"}],
                "secrets": [{"var_name": "SEC", "value": "hello", "key": "mykey"}],
            },
        )
        assert response.status_code == 201

        name = fake.name()
        response = await client.post(
            f"/api/v1/organization/{str(authed_org.id)}/environments",
            headers=headers,
            json={
                "name": name,
                "envvars": [{"var_name": "MY_VAR", "value": "hi"}],
                "secrets": [{"var_name": "SEC", "value": "hello", "key": "mykey"}],
            },
        )
        assert response.status_code == 201

        name = fake.name()
        response = await client.post(
            f"/api/v1/organization/{str(authed_org.id)}/environments",
            headers=headers,
            json={
                "name": name,
                "envvars": [{"var_name": "MY_VAR", "value": "hi"}],
                "secrets": [{"var_name": "SEC", "value": "hello", "key": "mykey"}],
            },
        )
        assert response.status_code == 201

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/environments",
        headers=headers,
        params={"limit": 1},
    )
    assert response.status_code == 200, response.json()
    environments = response.json()

    assert environments["count"] == 3
    assert len(environments["items"]) == 1

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/environments?page=2",
        headers=headers,
    )
    assert response.status_code == 200
    environments = response.json()

    assert environments["count"] == 3
    assert len(environments["items"]) == 2


@pytest.mark.anyio
async def test_environment_page_must_be_positive_or_zero(
    client: AsyncClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/environments?page=-1",
        headers=headers,
    )
    assert response.status_code == 422


@pytest.mark.anyio
async def test_environment_limit_must_be_positive_or_zero(
    client: AsyncClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/environments?limit=-1",
        headers=headers,
    )
    assert response.status_code == 422


@pytest.mark.anyio
async def test_environment_limit_cannot_be_greater_than_10(
    client: AsyncClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/environments?limit=20",
        headers=headers,
    )
    assert response.status_code == 422


@pytest.mark.anyio
async def test_get_environment_plans(
    client: AsyncClient, authed: None, fake: Faker, 
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    name = fake.name()

    with mock_gcp_calls():
        response = await client.post(
            f"/api/v1/organization/{str(authed_org.id)}/deployments",
            headers=headers,
            json={
                "name": name,
                "definition": {"type": "noop"},
            },
        )
        assert response.status_code == 201
        dep = response.json()
        assert "id" in dep
        assert dep["org_id"] == str(authed_org.id)

        dep_id = dep["id"]

        response = await client.post(
            f"/api/v1/organization/{str(authed_org.id)}/environments",
            headers=headers,
            json={
                "name": name,
                "envvars": [{"var_name": "MY_VAR", "value": "hi"}],
                "secrets": [{"var_name": "SEC", "value": "hello", "key": "mykey"}],
            },
        )
        assert response.status_code == 201
        env = response.json()
        env_id = env["id"]

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/plans",
        headers=headers,
        json={
            "environment": {"provider": "reliably_cloud", "id": env_id},
            "deployment": {"deployment_id": dep_id},
            "schedule": {"type": "now"},
            "experiments": [str(uuid.uuid4())],
        },
    )
    assert response.status_code == 201
    plan = response.json()
    plan_id = plan["id"]

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/environments/{env_id}/plans",
        headers=headers,
    )
    assert response.status_code == 200
    plan_ids = response.json()
    assert [plan_id] == plan_ids


@pytest.mark.anyio
async def test_cannot_environment_if_plan_still_exists(
    client: AsyncClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    name = fake.name()

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/deployments",
        headers=headers,
        json={
            "name": name,
            "definition": {"type": "noop"},
        },
    )
    assert response.status_code == 201
    dep = response.json()
    assert "id" in dep
    assert dep["org_id"] == str(authed_org.id)

    dep_id = dep["id"]

    with mock_gcp_calls():
        response = await client.post(
            f"/api/v1/organization/{str(authed_org.id)}/environments",
            headers=headers,
            json={
                "name": name,
                "envvars": [{"var_name": "MY_VAR", "value": "hi"}],
                "secrets": [{"var_name": "SEC", "value": "hello", "key": "mykey"}],
            },
        )
        assert response.status_code == 201
        env = response.json()
        env_id = env["id"]

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/plans",
        headers=headers,
        json={
            "environment": {"provider": "reliably_cloud", "id": env_id},
            "deployment": {"deployment_id": dep_id},
            "schedule": {"type": "now"},
            "experiments": [str(uuid.uuid4())],
        },
    )
    assert response.status_code == 201
    plan = response.json()
    plan_id = plan["id"]

    response = await client.delete(
        f"/api/v1/organization/{str(authed_org.id)}/environments/{env_id}",
        headers=headers,
    )
    assert response.status_code == 400
