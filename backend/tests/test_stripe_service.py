import pytest
from async_asgi_testclient import TestClient
from faker import Faker
from fastapi import FastAPI

from app.config import Settings, get_settings


@pytest.mark.anyio
async def test_get_checkout_session(
    application: FastAPI,
    client: TestClient,
    authed: None,
    fake: Faker,
    settings: Settings,
) -> None:
    application.dependency_overrides[get_settings] = lambda: settings
    try:
        authed_org, _, authed_token = authed
        headers = {
            "Authorization": f"Bearer {authed_token.token.decode('utf-8')}"
        }

        response = await client.get(
            f"/api/v1/organization/{str(authed_org.id)}/stripe/checkout_session",  # noqa
            headers=headers,
        )
        assert response.status_code == 200
    finally:
        application.dependency_overrides.pop(get_settings, None)
