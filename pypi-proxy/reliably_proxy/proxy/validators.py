from typing import Final

from fastapi import Depends, HTTPException, Path, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from typing_extensions import Annotated

from reliably_proxy.proxy import crud, models

__all__ = [
    "valid_allowed_package",
    "valid_allowed_project",
    "valid_customer",
]
security = HTTPBasic()
ALLOWED_PROJECT: Final = ("reliably-app",)
ALLOWED_PKG: Final = ("reliably_app",)


async def valid_customer(
    credentials: Annotated[HTTPBasicCredentials, Depends(security)],
) -> models.Customer:
    customer = await crud.get_customer_from_credentials(
        credentials.username, credentials.password
    )
    if not customer:  # pragma: no cover
        raise HTTPException(status.HTTP_403_FORBIDDEN)  # noqa

    return customer


def valid_allowed_project(package: Annotated[str, Path()]) -> str:
    if not package.startswith(ALLOWED_PROJECT):
        raise HTTPException(status.HTTP_404_NOT_FOUND)  # noqa

    return package


def valid_allowed_package(blob: Annotated[str, Path()]) -> str:
    if not blob.startswith(ALLOWED_PKG):
        raise HTTPException(status.HTTP_404_NOT_FOUND)  # noqa

    return blob
