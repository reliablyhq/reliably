import logging
from contextlib import asynccontextmanager
from functools import wraps
from typing import AsyncGenerator, Callable

import httpx
from opentelemetry.trace.status import Status, StatusCode

from reliably_app.config import get_settings
from reliably_app.observability import span

__all__ = ["register_contact", "register_account"]

logger = logging.getLogger("reliably_app")


@asynccontextmanager
async def active_campaign() -> AsyncGenerator[httpx.AsyncClient, None]:
    settings = get_settings()

    if not settings.ACTIVE_CAMPAIGN_KEY:
        raise ValueError("Active Campaign key has not been set")

    async with httpx.AsyncClient(http2=True, timeout=30) as c:
        c.base_url = httpx.URL(str(settings.ACTIVE_CAMPAIGN_URL))
        c.headers = httpx.Headers(
            {"Api-Token": str(settings.ACTIVE_CAMPAIGN_KEY.get_secret_value())}
        )
        yield c


def skip_if_settings_notset(f: Callable) -> Callable:
    @wraps
    async def wrapper(*args, **kwargs) -> None:  # type: ignore
        settings = get_settings()
        if not settings.ACTIVE_CAMPAIGN_KEY:
            return None
        return await f(*args, **kwargs)

    return wrapper


@skip_if_settings_notset
async def register_account(org_id: str, org_name: str) -> None:
    attrs = {"org": org_name, "org_id": org_id}
    with span("ac-create-account", attributes=attrs) as s:
        async with active_campaign() as ac:
            r = await ac.post(
                "/api/3/accounts",
                json={
                    "account": {
                        "name": org_name,
                        "owner": 1,
                        "fields": {
                            "customFieldId": 15,
                            "fieldValue": str(org_id),
                        },
                    }
                },
            )

            if r.status_code > 399:
                s.set_status(Status(StatusCode.ERROR))
                logger.error(
                    f"Failed to create AC account: '{org_name}' [{org_id}]: "
                    f"{r.status_code} => {r.text}",
                )


@skip_if_settings_notset
async def register_contact(
    user_id: str, email: str, firstname: str, lastname: str
) -> None:
    attrs = {"id": user_id, "email": email}
    with span("ac-create-contact", attributes=attrs) as s:
        async with active_campaign() as ac:
            r = await ac.post(
                "/api/3/contacts",
                json={
                    "contact": {
                        "email": email,
                        "firstName": firstname,
                        "lastName": lastname,
                    }
                },
            )

            if r.status_code > 399:
                s.set_status(Status(StatusCode.ERROR))
                logger.error(
                    f"Failed to create AC contact for user '{user_id}': "
                    f"{r.status_code} => {r.text}",
                )

    contact_id = r.json()["id"]

    settings = get_settings()
    list_id = settings.ACTIVE_CAMPAIGN_NEW_USER_LIST_ID

    attrs = {"id": user_id, "email": email, "contact_id": contact_id}
    with span("ac-subscribe-contact-to-list", attributes=attrs) as s:
        async with active_campaign() as ac:
            r = await ac.post(
                "/api/3/contactLists",
                json={
                    "contactList": {
                        "list": list_id,
                        "contact": contact_id,
                        "status": "1",
                    }
                },
            )

            if r.status_code > 399:
                s.set_status(Status(StatusCode.ERROR))
                logger.error(
                    f"Failed to subscribe AC contact to list '{user_id}': "
                    f"{r.status_code} => {r.text}",
                )
