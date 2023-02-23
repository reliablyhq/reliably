import logging
from typing import Dict, Literal

import stripe
from fastapi import APIRouter, Depends, HTTPException, Request, status
from opentelemetry.trace.status import Status, StatusCode
from sqlalchemy.ext.asyncio import AsyncSession

from app import organization
from app.config import get_settings
from app.dependencies.database import get_db
from app.dependencies.org import valid_org
from app.observability import span

from . import crud, schemas

__all__ = ["router"]

router = APIRouter(prefix="/billing")
logger = logging.getLogger(__file__)


@router.post(
    "/events",
    response_model=Dict[Literal["success"], bool],
    status_code=status.HTTP_200_OK,
    description="Receive billing events",
    tags=["Webhook", "Billing"],
    summary="Receive billing events",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.CheckoutSession,
            "description": "OK Response",
        }
    },
)
async def receive_billing_event(
    request: Request,
    db: AsyncSession = Depends(get_db),
    org: organization.models.Organization = Depends(valid_org),
) -> Dict[Literal["success"], bool]:
    with span("payment-checkout-session-event") as s:
        sig = request.headers.get("STRIPE_SIGNATURE")
        if not sig:
            s.set_status(Status(StatusCode.ERROR), "missing signature header")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)

        payload = await request.body()
        if not payload:
            s.set_status(Status(StatusCode.ERROR), "missing event payload")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)

        settings = get_settings()

        try:
            event = stripe.Webhook.construct_event(
                payload, sig, settings.STRIPE_WEBHOOK_SECRET
            )
        except (ValueError, stripe.error.SignatureVerificationError):
            s.set_status(Status(StatusCode.ERROR), "stripe signature failed")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)

        await handle_event(db, event)

        return {"success": True}


async def handle_event(db: AsyncSession, event: stripe.Event) -> None:
    if event["type"] == "checkout.session.async_payment_failed":
        session = event["data"]["object"]
    elif event["type"] == "checkout.session.async_payment_succeeded":
        session = event["data"]["object"]
    elif event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
    elif event["type"] == "checkout.session.expired":
        session = event["data"]["object"]

    session_id = session["id"]
    await crud.update_payment_by_session_id(
        db, session_id, session.to_dict_recursive()
    )
