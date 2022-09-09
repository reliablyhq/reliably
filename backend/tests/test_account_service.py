from uuid import uuid4

import pytest
from async_asgi_testclient import TestClient
from faker import Faker


@pytest.mark.anyio
async def test_get_users_returns_a_list_of_users(
    client: TestClient, authed: None, fake: Faker
) -> None:
    _, authed_user, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.get("/api/v1/user", headers=headers)
    assert response.status_code == 200

    users = response.json()
    assert len(users) == 1
    assert users[0]["email"] == authed_user.email
    assert users[0]["username"] == authed_user.username


@pytest.mark.anyio
async def test_get_user_returns_a_single_user(
    client: TestClient, authed: None, fake: Faker
) -> None:
    _, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    username = fake.name()
    email = fake.company_email()
    response = await client.post(
        "/api/v1/user",
        json={"username": username, "email": email, "openid": {"sub": "xyz"}},
        headers=headers,
    )
    assert response.status_code == 201
    user = response.json()

    response = await client.get(f"/api/v1/user/{user['id']}", headers=headers)
    assert response.status_code == 200

    u = response.json()
    assert u["id"] == user["id"]
    assert u["username"] == user["username"]
    assert u["email"] == user["email"]


@pytest.mark.anyio
async def test_cannot_create_two_users_with_same_email(
    client: TestClient, authed: None, fake: Faker
) -> None:
    _, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    username = fake.name()
    email = fake.company_email()
    response = await client.post(
        "/api/v1/user",
        json={"username": username, "email": email, "openid": {"sub": "xyz"}},
        headers=headers,
    )
    assert response.status_code == 201

    username = fake.name()
    response = await client.post(
        "/api/v1/user",
        json={"username": username, "email": email, "openid": {"sub": "xyz"}},
        headers=headers,
    )
    assert response.status_code == 409


@pytest.mark.anyio
async def test_cannot_create_two_users_with_same_username(
    client: TestClient, authed: None, fake: Faker
) -> None:
    _, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    username = fake.name()
    email = fake.company_email()
    response = await client.post(
        "/api/v1/user",
        json={"username": username, "email": email, "openid": {"sub": "xyz"}},
        headers=headers,
    )
    assert response.status_code == 201

    email = fake.company_email()
    response = await client.post(
        "/api/v1/user",
        json={"username": username, "email": email, "openid": {"sub": "xyz"}},
        headers=headers,
    )
    assert response.status_code == 409


@pytest.mark.anyio
async def test_user_not_found_returns_404(
    client: TestClient, authed: None
) -> None:
    _, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.get(f"/api/v1/user/{uuid4()}", headers=headers)
    assert response.status_code == 404
