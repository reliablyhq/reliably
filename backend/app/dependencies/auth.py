from typing import Tuple

from fastapi import Depends, HTTPException, Security, status
from fastapi.security.api_key import APIKeyBase, APIKeyHeader
from opentelemetry.trace.status import StatusCode
from pydantic import UUID4
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app import account, organization, token
from app.observability import span

from .database import get_db
from .org import valid_org

__all__ = ["validate_auth", "with_user_in_org", "with_admin_user"]


class APIKeySession(APIKeyBase):  # pragma: no cover
    def __init__(
        self,
        *,
        name: str,
    ):
        self.name = name

    async def __call__(self, request: Request) -> str | None:
        api_key = request.session.get(self.name)
        return api_key


api_key_header = APIKeyHeader(name="Authorization", auto_error=False)
api_key_session = APIKeySession(name="user")


async def validate_auth(
    request: Request,
    authorization: str = Security(api_key_header),
    user_id: str = Security(api_key_session),
    db: AsyncSession = Depends(get_db),
) -> Tuple[UUID4 | None, UUID4, UUID4 | None]:
    attrs = {"user_id": str(user_id)}

    with span("validate-auth", attributes=attrs) as s:
        if not authorization and not user_id:
            s.set_status(StatusCode.ERROR, "Missing credentials")
            raise HTTPException(
                status.HTTP_401_UNAUTHORIZED,
                detail="Missing credentials in request",
            )

        # API calls require the Authorization header
        if request.url.path.startswith("/api/v1") and not authorization:
            s.set_status(StatusCode.ERROR, "Missing Auth header")
            raise HTTPException(
                status.HTTP_401_UNAUTHORIZED,
                detail="Missing Authorization header in request headers",
            )

        # Web calls require a session
        if not request.url.path.startswith("/api/v1") and not user_id:
            s.set_status(StatusCode.ERROR, "Missing session cookie")
            raise HTTPException(
                status.HTTP_401_UNAUTHORIZED,
                detail="Missing session cookie in request headers",
            )

        if authorization:
            scheme, _, param = authorization.partition(" ")
            if not scheme or scheme.lower() != "bearer":
                s.set_status(StatusCode.ERROR, "invalid auth header")
                raise HTTPException(
                    status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid Authorization header format",
                )

            try:
                token_value = param.encode("utf-8")
            except UnicodeEncodeError:
                s.set_status(StatusCode.ERROR, "invalid auth encoding")
                raise HTTPException(
                    status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid bearer token encoding",
                )

            if len(token_value) != 32:
                s.set_status(StatusCode.ERROR, "invalid auth length")
                raise HTTPException(
                    status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid bearer token length",
                )

            user_token = await token.crud.get_by_token_value(db, token_value)
            if not user_token:
                s.set_status(StatusCode.ERROR, "invalid token")
                raise HTTPException(
                    status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
                )

            if user_token.revoked:
                s.set_status(StatusCode.ERROR, "token revoked")
                raise HTTPException(
                    status.HTTP_401_UNAUTHORIZED,
                    detail="Token has been revoked",
                )

            s.set_attribute("org_id", str(user_token.org_id))
            s.set_attribute("token_id", str(user_token.id))

            return (
                user_token.org_id,
                user_token.user_id,  # type: ignore
                user_token.id,
            )
        else:
            return None, user_id, None  # type: ignore


async def with_user_in_org(
    creds: Tuple[UUID4 | None, UUID4, UUID4 | None] = Depends(validate_auth),
    org: organization.models.Organization = Depends(valid_org),
    db: AsyncSession = Depends(get_db),
) -> account.models.User:
    with span("with-user-in-org") as s:
        _, user_id, _ = creds
        s.set_attribute("user_id", str(user_id))

        user = await account.crud.get_user(db, user_id)
        if not user:
            s.set_status(StatusCode.ERROR, "user not found")
            raise HTTPException(status.HTTP_401_UNAUTHORIZED)

        s.set_attribute("org_id", str(org.id))
        if not await organization.crud.does_user_belong_to_org(
            db, org.id, user_id  # type: ignore
        ):
            s.set_status(StatusCode.ERROR, "user not authorized in org")
            raise HTTPException(status.HTTP_403_FORBIDDEN)

        if await organization.crud.is_deleted(db, org.id):  # type: ignore
            s.set_status(StatusCode.ERROR, "org was deleted")
            raise HTTPException(status.HTTP_410_GONE)

        return user


async def with_user(
    creds: Tuple[UUID4 | None, UUID4, UUID4 | None] = Depends(validate_auth),
    db: AsyncSession = Depends(get_db),
) -> account.models.User:
    with span("with-user") as s:
        _, user_id, _ = creds
        s.set_attribute("user_id", str(user_id))

        user = await account.crud.get_user(db, user_id)
        if not user:
            s.set_status(StatusCode.ERROR, "user not found")
            raise HTTPException(status.HTTP_401_UNAUTHORIZED)

        return user


async def with_admin_user(
    creds: Tuple[UUID4 | None, UUID4, UUID4 | None] = Depends(validate_auth),
    db: AsyncSession = Depends(get_db),
) -> account.models.User:
    with span("with-admin-user") as s:
        _, user_id, _ = creds
        s.set_attribute("user_id", str(user_id))

        user = await account.crud.get_user(db, user_id)
        if not user:
            s.set_status(StatusCode.ERROR, "user not found")
            raise HTTPException(status.HTTP_401_UNAUTHORIZED)

        return user
