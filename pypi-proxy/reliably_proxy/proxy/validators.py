from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from typing_extensions import Annotated

from reliably_proxy.proxy import crud, models

__all__ = [
    "valid_customer",
]
security = HTTPBasic()


async def valid_customer(
    credentials: Annotated[HTTPBasicCredentials, Depends(security)],
) -> models.Customer:
    customer = await crud.get_customer_from_credentials(
        credentials.username, credentials.password
    )
    if not customer:  # pragma: no cover
        raise HTTPException(status.HTTP_403_FORBIDDEN)  # noqa

    return customer
