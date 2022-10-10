from unittest.mock import patch

import pytest
from async_asgi_testclient import TestClient
from faker import Faker

from app.config import Settings


@pytest.mark.anyio
@patch("app.stripe.service.get_settings", autospec=True)
async def test_get_checkout_session(
    get_settings,
    client: TestClient,
    authed: None,
    fake: Faker,
    settings: Settings,
) -> None:
    get_settings.return_value = settings

    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.get(
        f"/api/v1/organization/{str(authed_org.id)}/stripe/checkout_session",
        headers=headers,
    )
    assert response.status_code == 200
