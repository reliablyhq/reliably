import pytest

from reliably_proxy.proxy import crud


@pytest.mark.anyio
async def test_get_customer_from_credentials(stack_ready):
    name = "mycompany3"
    token = "abc3"

    await crud.add_customer(name, token)

    c = await crud.get_customer_from_credentials(name, token)
    assert c is not None
    assert c.definition == {}


@pytest.mark.anyio
async def test_get_customer_from_credentials_missing_customer(stack_ready):
    name = "mycompany2"
    token = "abc2"

    await crud.add_customer(name, token)

    c = await crud.get_customer_from_credentials(name, "cdf")
    assert c is None
