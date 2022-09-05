from uuid import uuid4

import pytest
from async_asgi_testclient import TestClient
from faker import Faker


@pytest.mark.anyio
async def test_get_organizations_of_an_user(
    client: TestClient, fake: Faker
) -> None:
    pass


@pytest.mark.anyio
async def test_get_org_returns_a_single_org(
    client: TestClient, fake: Faker
) -> None:
    name = fake.company()
    response = await client.post("/organization/", json={"name": name})
    assert response.status_code == 201
    org = response.json()

    response = await client.get(f"/organization/{org['id']}")
    assert response.status_code == 200

    o = response.json()
    assert o["id"] == org["id"]
    assert o["name"] == org["name"]


@pytest.mark.anyio
async def test_cannot_create_two_orgs_with_same_name(
    client: TestClient, fake: Faker
) -> None:
    company = fake.company()
    response = await client.post("/organization/", json={"name": company})
    assert response.status_code == 201

    response = await client.post("/organization/", json={"name": company})
    assert response.status_code == 409


@pytest.mark.anyio
async def test_org_not_found_returns_404(client: TestClient) -> None:
    response = await client.get(f"/organization/{uuid4()}")
    assert response.status_code == 404


@pytest.mark.anyio
async def test_can_add_and_remove_users_to_an_organization(
    client: TestClient, fake: Faker
) -> None:
    username = fake.name()
    email = fake.company_email()
    response = await client.post(
        "/user/", json={"username": username, "email": email}
    )
    assert response.status_code == 201
    user = response.json()

    name = fake.company()
    response = await client.post("/organization/", json={"name": name})
    assert response.status_code == 201
    org = response.json()

    response = await client.post(
        f"/organization/{org['id']}/users", json={"user_id": user["id"]}
    )
    assert response.status_code == 200, response.json()

    response = await client.get(f"/organization/{org['id']}/users")
    assert response.status_code == 200
    users = response.json()
    assert len(users) == 1

    response = await client.delete(
        f"/organization/{org['id']}/users/{user['id']}"
    )
    assert response.status_code == 200

    response = await client.get(f"/organization/{org['id']}/users")
    assert response.status_code == 200
    users = response.json()
    assert len(users) == 0
