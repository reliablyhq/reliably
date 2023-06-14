from base64 import b64encode

import pytest
from httpx import AsyncClient


@pytest.mark.anyio
async def __test_get_package_index(
    client: AsyncClient,
    authed: None,
    mock_registry: None,
) -> None:
    customer = authed
    creds = b64encode(f"{customer.name}:{customer.token}".encode("ascii")).decode("ascii")

    with mock_registry():
        response = await client.get("/reliably-app-678/", headers={
            "Authorization": f"Basic {creds}"
        })
        assert response.status_code == 200
        assert response.text == "<html>http://example.com/myregistry/simple/reliably-app-678/</html>"


@pytest.mark.anyio
async def test_get_package_index_not_found(
    client: AsyncClient,
    authed: None,
    mock_registry_not_found: None,
) -> None:
    customer = authed
    creds = b64encode(f"{customer.name}:{customer.token}".encode("ascii")).decode("ascii")

    with mock_registry_not_found():
        response = await client.get("/reliably-app-678/", headers={
            "Authorization": f"Basic {creds}"
        })
        assert response.status_code == 404


@pytest.mark.anyio
async def test_get_package_blob(
    client: AsyncClient,
    authed: None,
    mock_registry_blob: None,
) -> None:
    customer = authed
    creds = b64encode(f"{customer.name}:{customer.token}".encode("ascii")).decode("ascii")

    with mock_registry_blob():
        response = await client.get("/reliably-app-678/reliably_app.whl", headers={
            "Authorization": f"Basic {creds}"
        })
        assert response.status_code == 200
        assert response.text == "blah blah blah"
