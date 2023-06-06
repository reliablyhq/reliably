from urllib.parse import urljoin, urlparse

import httpx
from fastapi import APIRouter, Depends, HTTPException
from fastapi.requests import Request
from fastapi.responses import HTMLResponse, StreamingResponse
from starlette.background import BackgroundTask

from reliably_proxy.proxy import models, validators

__all__ = ["router"]

router = APIRouter(prefix="/pypi")
client = httpx.AsyncClient(http2=True)


@router.get("/{package}/")
async def index(
    package: str,
    request: Request,
    customer: models.Customer = Depends(validators.valid_customer),
) -> HTMLResponse:
    public_base_url = request.app.public_base_url
    base_url = request.app.registry_base_url
    registry_path = urlparse(f"{base_url}/simple").path
    url = f"{base_url}/simple/{package}/"

    print(public_base_url, base_url, url)

    async with httpx.AsyncClient(http2=True) as c:
        r = await c.get(
            url,
            headers={
                "Authorization": f"Bearer {request.app.gcp_access_token}",
                "Accept": "application/vnd.pypi.simple.v1+json",
            },
        )

        if r.status_code > 399:
            raise HTTPException(status_code=r.status_code)

        html = r.text
        print(html)
        html = html.replace(registry_path, public_base_url)
        print(html)

        return HTMLResponse(html)


@router.get("/{package}/{blob}")
async def fetch(
    package: str,
    blob: str,
    request: Request,
    customer: models.Customer = Depends(validators.valid_customer),
) -> StreamingResponse:
    base_url = request.app.registry_base_url
    url = f"{base_url}/simple/{package}/{blob}"

    async with httpx.AsyncClient(http2=True) as c:
        r = await c.get(
            url,
            headers={"Authorization": f"Bearer {request.app.gcp_access_token}"},
        )

    if r.status_code > 399:
        raise HTTPException(status_code=r.status_code)

    ct = r.headers["content-type"]
    loc = r.headers["location"]
    url = f"{urljoin(base_url, loc)}"

    req = client.build_request(
        "GET",
        url,
        headers={"Authorization": f"Bearer {request.app.gcp_access_token}"},
    )
    r = await client.send(req, stream=True)
    if r.status_code > 399:
        raise HTTPException(status_code=r.status_code)

    return StreamingResponse(
        r.aiter_raw(), media_type=ct, background=BackgroundTask(r.aclose)
    )
