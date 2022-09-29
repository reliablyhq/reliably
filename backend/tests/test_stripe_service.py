import os

import pytest
from async_asgi_testclient import TestClient
from faker import Faker


@pytest.mark.anyio
async def test_get_checkout_session(
    client: TestClient, authed: None, fake: Faker
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    os.environ["HOSTNAME"] = "http://0.0.0.0:8090"
    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/stripe/checkout_session",
        headers=headers,
    )
    assert response.status_code == 200
    # TODO: add additional tests for this endpoint
    os.environ.pop("HOSTNAME", None)
