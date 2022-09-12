import uuid
import pytest
from async_asgi_testclient import TestClient
from faker import Faker

from app.database import SessionLocal


@pytest.mark.anyio
async def test_create_plan(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    env_name = fake.name()
    dep_id = str(uuid.uuid4())

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/plans",
        headers=headers,
        json={
            "environment": {
                "type": "github",
                "name": env_name
            },
            "deployment": {
                "deployment_id": dep_id
            },
            "schedule": {
                "type": "now"
            }
        },
    )
    assert response.status_code == 201
    plan = response.json()
    assert "id" in plan
    assert plan["definition"]["deployment"]["deployment_id"] == dep_id
    assert plan["definition"]["environment"]["provider"] == "github"
    assert plan["definition"]["environment"]["name"] == env_name
    assert plan["definition"]["schedule"]["type"] == "now"


@pytest.mark.anyio
async def test_list_plans(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    env_name = fake.name()
    dep_id = str(uuid.uuid4())

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/plans",
        headers=headers,
        json={
            "environment": {
                "type": "github",
                "name": env_name
            },
            "deployment": {
                "deployment_id": dep_id
            },
            "schedule": {
                "type": "now"
            }
        },
    )
    assert response.status_code == 201
    plan = response.json()

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/plans",
        headers=headers,
    )
    assert response.status_code == 200
    plans = response.json()

    assert plans["count"] == 1
    assert len(plans["items"]) == 1
    assert plans["items"][0]["id"] == plan["id"]


@pytest.mark.anyio
async def test_paginate_plans(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    env_name = fake.name()
    dep_id = str(uuid.uuid4())

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/plans",
        headers=headers,
        json={
            "environment": {
                "type": "github",
                "name": env_name
            },
            "deployment": {
                "deployment_id": dep_id
            },
            "schedule": {
                "type": "now"
            }
        },
    )
    assert response.status_code == 201

    env_name = fake.name()
    dep_id = str(uuid.uuid4())

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/plans",
        headers=headers,
        json={
            "environment": {
                "type": "github",
                "name": env_name
            },
            "deployment": {
                "deployment_id": dep_id
            },
            "schedule": {
                "type": "now"
            }
        },
    )
    assert response.status_code == 201

    env_name = fake.name()
    dep_id = str(uuid.uuid4())

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/plans",
        headers=headers,
        json={
            "environment": {
                "type": "github",
                "name": env_name
            },
            "deployment": {
                "deployment_id": dep_id
            },
            "schedule": {
                "type": "now"
            }
        },
    )
    assert response.status_code == 201

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/plans",
        headers=headers, query_string={"limit": 1}
    )
    assert response.status_code == 200, response.json()
    plans = response.json()

    assert plans["count"] == 3
    assert len(plans["items"]) == 1

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/plans?page=1",
        headers=headers,
    )
    assert response.status_code == 200
    plans = response.json()

    assert plans["count"] == 3
    assert len(plans["items"]) == 2


@pytest.mark.anyio
async def test_delete_plan(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    env_name = fake.name()
    dep_id = str(uuid.uuid4())

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/plans",
        headers=headers,
        json={
            "environment": {
                "type": "github",
                "name": env_name
            },
            "deployment": {
                "deployment_id": dep_id
            },
            "schedule": {
                "type": "now"
            }
        },
    )
    assert response.status_code == 201
    plan = response.json()
    plan_id = plan["id"]

    response = await client.delete(
        f"/api/v1/organization/{str(authed_org.id)}/plans/{plan_id}",
        headers=headers,
    )
    assert response.status_code == 200

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/plans/{plan_id}",
        headers=headers,
    )
    assert response.status_code == 404


@pytest.mark.anyio
async def test_cannot_get_token_from_another_org(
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

    env_name = fake.name()
    dep_id = str(uuid.uuid4())

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/plans",
        headers=headers,
        json={
            "environment": {
                "type": "github",
                "name": env_name
            },
            "deployment": {
                "deployment_id": dep_id
            },
            "schedule": {
                "type": "now"
            }
        },
    )
    assert response.status_code == 201
    plan = response.json()

    response = await client.get(
        f"/api/v1/organization/{str(org['id'])}/plans/{plan['id']}",
        headers=headers,
    )
    assert response.status_code == 404

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/plans/{plan['id']}",
        headers=headers,
    )
    assert response.status_code == 200


@pytest.mark.anyio
async def test_cannot_delete_token_from_another_org(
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

    env_name = fake.name()
    dep_id = str(uuid.uuid4())

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/plans",
        headers=headers,
        json={
            "environment": {
                "type": "github",
                "name": env_name
            },
            "deployment": {
                "deployment_id": dep_id
            },
            "schedule": {
                "type": "now"
            }
        },
    )
    assert response.status_code == 201
    plan = response.json()

    response = await client.delete(
        f"/api/v1/organization/{str(org['id'])}/plans/{plan['id']}",
        headers=headers,
    )
    assert response.status_code == 404


    response = await client.delete(
        f"/api/v1/organization/{str(authed_org.id)}/plans/{plan['id']}",
        headers=headers,
    )
    assert response.status_code == 200


@pytest.mark.anyio
async def test_plan_page_must_be_positive_or_zero(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/plans?page=-1",
        headers=headers,
    )
    assert response.status_code == 422


@pytest.mark.anyio
async def test_plan_limit_must_be_positive_or_zero(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/plans?limit=-1",
        headers=headers,
    )
    assert response.status_code == 422


@pytest.mark.anyio
async def test_plan_limit_cannot_be_greater_than_10(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/plans?limit=20",
        headers=headers,
    )
    assert response.status_code == 422
