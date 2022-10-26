from contextlib import contextmanager

import httpx

from .config import get_settings

__all__ = ["reliably_client"]


@contextmanager
def reliably_client() -> httpx.Client:
    settings = get_settings()
    host = settings.service.host
    org_id = settings.organization.id
    token = settings.agent.token

    with httpx.Client(
        http2=True,
        base_url=f"{host}/api/v1/organization/{org_id}",
        headers={"Authorization": f"Bearer {token.get_secret_value()}"},
    ) as c:
        yield c
