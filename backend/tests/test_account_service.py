from uuid import uuid4

from faker import Faker
from fastapi.testclient import TestClient


def test_get_users_returns_a_list_of_users(
    client: TestClient, fake: Faker
) -> None:
    response = client.get("/user/")
    assert response.status_code == 200
    assert response.json() == []

    username = fake.name()
    email = fake.company_email()
    response = client.post(
        "/user/", json={"username": username, "email": email}
    )
    assert response.status_code == 201

    response = client.get("/user/")
    assert response.status_code == 200
    users = response.json()
    assert len(users) == 1


def test_get_user_returns_a_single_user(
    client: TestClient, fake: Faker
) -> None:
    username = fake.name()
    email = fake.company_email()
    response = client.post(
        "/user/", json={"username": username, "email": email}
    )
    assert response.status_code == 201
    user = response.json()

    response = client.get(f"/user/{user['id']}")
    assert response.status_code == 200

    u = response.json()
    assert u["id"] == user["id"]
    assert u["username"] == user["username"]
    assert u["email"] == user["email"]


def test_cannot_create_two_users_with_same_email(
    client: TestClient, fake: Faker
) -> None:
    username = fake.name()
    email = fake.company_email()
    response = client.post(
        "/user/", json={"username": username, "email": email}
    )
    assert response.status_code == 201

    username = fake.name()
    response = client.post(
        "/user/", json={"username": username, "email": email}
    )
    assert response.status_code == 409


def test_cannot_create_two_users_with_same_username(
    client: TestClient, fake: Faker
) -> None:
    username = fake.name()
    email = fake.company_email()
    response = client.post(
        "/user/", json={"username": username, "email": email}
    )
    assert response.status_code == 201

    email = fake.company_email()
    response = client.post(
        "/user/", json={"username": username, "email": email}
    )
    assert response.status_code == 409


def test_user_not_found_returns_404(client: TestClient, fake: Faker) -> None:
    response = client.get(f"/user/{uuid4()}")
    assert response.status_code == 404
