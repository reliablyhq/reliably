from typing import Any

from fastapi import APIRouter, Query, Request
from pydantic import UUID4

__all__ = ["router"]

router = APIRouter(prefix="/slack")


@router.post("/events")
async def endpoint(req: Request) -> Any:
    return await req.app.bots.slack.handle(req)


@router.get("/install")
async def install(req: Request) -> Any:
    return await req.app.bots.slack.handle(req)


@router.get("/oauth_redirect")
async def oauth_redirect(req: Request, org: UUID4 = Query()) -> Any:
    return await req.app.bots.slack.handle(req)
