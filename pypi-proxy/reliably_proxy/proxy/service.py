from urllib.parse import urljoin

import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.requests import Request
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from starlette.background import BackgroundTask

from reliably_proxy.proxy import models, validators
from reliably_proxy.tasks import get_gcp_token

__all__ = ["router"]

router = APIRouter(prefix="/pypi")
client = httpx.AsyncClient(http2=True)


@router.head("")
@router.get("")
async def index(
    customer: models.Customer = Depends(validators.valid_customer),
) -> JSONResponse:
    return JSONResponse(None)


@router.head("/simple")
@router.get("/simple")
async def simple(
    customer: models.Customer = Depends(validators.valid_customer),
) -> HTMLResponse:
    if not customer.scope:
        raise HTTPException(status.HTTP_404_NOT_FOUND)

    h = f"""<html><head><title>Reliably Python Package Index</title></head><body><a href="/reliably-app-{customer.scope}[onpremise]/"></a></body></html>"""  # noqa E501

    return HTMLResponse(h)


@router.head("/{package}/")
@router.get("/{package}/")
async def packages(
    request: Request,
    package: str = Depends(validators.valid_allowed_project),
    customer: models.Customer = Depends(validators.valid_customer),
) -> HTMLResponse:
    if customer.scope and customer.scope not in package:
        raise HTTPException(status.HTTP_404_NOT_FOUND)

    token = request.app.gcp_access_token
    if not token:
        token = await get_gcp_token()

    public_base_url = str(request.app.public_base_url)
    base_url = str(request.app.registry_base_url)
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
    request: Request,
    package: str = Depends(validators.valid_allowed_project),
    blob: str = Depends(validators.valid_allowed_package),
    customer: models.Customer = Depends(validators.valid_customer),
) -> StreamingResponse:
    if customer.scope and customer.scope not in package:
        raise HTTPException(status.HTTP_404_NOT_FOUND)

    token = request.app.gcp_access_token
    if not token:
        token = await get_gcp_token()

    base_url = str(request.app.registry_base_url)
    url = f"{base_url}/{package}/{blob}"

    async with httpx.AsyncClient(http2=True) as c:
        r = await c.get(
            url,
            headers={"Authorization": f"Bearer {token}"},
        )

    if r.status_code > 399:
        raise HTTPException(status_code=r.status_code)

    ct = r.headers["content-type"]
    loc = r.headers["location"]
    url = f"{urljoin(base_url, loc)}"

    req = client.build_request(
        "GET",
        url,
        headers={"Authorization": f"Bearer {token}"},
    )
    r = await client.send(req, stream=True)
    if r.status_code > 399:
        raise HTTPException(status_code=r.status_code)

    return StreamingResponse(
        r.aiter_raw(), media_type=ct, background=BackgroundTask(r.aclose)
    )
