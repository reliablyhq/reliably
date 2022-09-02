from uuid import uuid4

from faker import Faker
from fastapi.testclient import TestClient


def test_get_organizations_of_an_user(
    client: TestClient, fake: Faker
) -> None:
    pass



def test_get_org_returns_a_single_org(
    client: TestClient, fake: Faker
) -> None:
    name = fake.company()
    response = client.post(
        "/organization/", json={"name": name}
    )
    assert response.status_code == 201
    org = response.json()

    response = client.get(f"/organization/{org['id']}")
    assert response.status_code == 200

    o = response.json()
    assert o["id"] == org["id"]
    assert o["name"] == org["name"]


def test_cannot_create_two_orgs_with_same_name(
    client: TestClient, fake: Faker
) -> None:
    company = fake.company()
    response = client.post(
        "/organization/", json={"name": company}
    )
    assert response.status_code == 201

    response = client.post(
        "/organization/", json={"name": company}
    )
    assert response.status_code == 409


def test_org_not_found_returns_404(client: TestClient) -> None:
    response = client.get(f"/organization/{uuid4()}")
    assert response.status_code == 404


def test_can_add_and_remove_users_to_an_organization(
    client: TestClient, fake: Faker
) -> None:
    username = fake.name()
    email = fake.company_email()
    response = client.post(
        "/user/", json={"username": username, "email": email}
    )
    assert response.status_code == 201
    user = response.json()

    name = fake.company()
    response = client.post(
        "/organization/", json={"name": name}
    )
    assert response.status_code == 201
    org = response.json()

    response = client.post(
        f"/organization/{org['id']}/users", json={"user_id": user["id"]}
    )
    assert response.status_code == 200, response.json()

    response = client.get(f"/organization/{org['id']}/users")
    assert response.status_code == 200
    users = response.json()
    assert len(users) == 1

    response = client.delete(
        f"/organization/{org['id']}/users/{user['id']}"
    )
    assert response.status_code == 200

    response = client.get(f"/organization/{org['id']}/users")
    assert response.status_code == 200
    users = response.json()
    assert len(users) == 0
