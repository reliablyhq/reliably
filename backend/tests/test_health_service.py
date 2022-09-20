import pytest
from async_asgi_testclient import TestClient


@pytest.mark.anyio
async def test_health(
    client: TestClient,
    authed: None,
) -> None:
    response = await client.get("/health")
    assert response.status_code == 200
