from urllib.parse import urljoin

import httpx
from fastapi import APIRouter, Depends, HTTPException
from fastapi.requests import Request
from fastapi.responses import HTMLResponse, StreamingResponse
from starlette.background import BackgroundTask

from reliably_proxy.proxy import models, validators
from reliably_proxy.tasks import get_gcp_token

__all__ = ["router"]

router = APIRouter(prefix="/pypi")
client = httpx.AsyncClient(http2=True)


@router.get("/{package}/")
async def index(
    package: str,
    request: Request,
    customer: models.Customer = Depends(validators.valid_customer),
) -> HTMLResponse:
    token = request.app.gcp_access_token
    if not token:
        token = await get_gcp_token()

    public_base_url = request.app.public_base_url
    base_url = request.app.registry_base_url
    url = f"{base_url}/simple/{package}/"

    async with httpx.AsyncClient(http2=True) as c:
        r = await c.get(
            url,
            headers={
                "Authorization": f"Bearer {token}",
            },
        )

        if r.status_code > 399:
            raise HTTPException(status_code=r.status_code)

        html = r.text
        html = html.replace(base_url, public_base_url)

        return HTMLResponse(html)


@router.get("/{package}/{blob}")
async def fetch(
    package: str,
    blob: str,
    request: Request,
    customer: models.Customer = Depends(validators.valid_customer),
) -> StreamingResponse:
    print(blob)
    token = request.app.gcp_access_token
    if not token:
        token = await get_gcp_token()

    base_url = request.app.registry_base_url
    url = f"{base_url}/simple/{package}/{blob}"
    print(url)

    async with httpx.AsyncClient(http2=True) as c:
        r = await c.get(
            url,
            headers={"Authorization": f"Bearer {token}"},
        )

    print(r.status_code)
    if r.status_code > 399:
        raise HTTPException(status_code=r.status_code)

    ct = r.headers["content-type"]
    loc = r.headers["location"]
    url = f"{urljoin(base_url, loc)}"
    print(url)

    req = client.build_request(
        "GET",
        url,
        headers={"Authorization": f"Bearer {token}"},
    )
    r = await client.send(req, stream=True)
    print(r.status_code)
    if r.status_code > 399:
        raise HTTPException(status_code=r.status_code)

    return StreamingResponse(
        r.aiter_raw(), media_type=ct, background=BackgroundTask(r.aclose)
    )
