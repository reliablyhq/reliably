import logging
from typing import Dict, Literal

import stripe
from fastapi import APIRouter, Depends, HTTPException, Request, status
from opentelemetry.trace.status import Status, StatusCode
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import SessionLocal
from app.dependencies.database import get_db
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
) -> Dict[Literal["success"], bool]:
    with span("billing-webhook-event") as s:
        sig = request.headers.get("HTTP_STRIPE_SIGNATURE")
        if not sig:
            s.set_status(StatusCode.ERROR, "missing signature header")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)

        payload = await request.body()
        if not payload:
            s.set_status(StatusCode.ERROR, "missing event payload")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)

        settings = get_settings()

        try:
            event = stripe.Webhook.construct_event(
                payload, sig, settings.STRIPE_WEBHOOK_SECRET
            )
        except (ValueError, stripe.error.SignatureVerificationError) as x:
            s.record_exception(x)
            s.set_status(StatusCode.ERROR, "stripe signature failed")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)

        try:
            await handle_event(db, event)
        except Exception as x:
            s.record_exception(x)
            s.set_status(Status(StatusCode.ERROR))
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        return {"success": True}


async def handle_event(db: AsyncSession, event: stripe.Event) -> None:
    match event["type"]:
        case "invoice.paid":
            invoice = event["data"]["object"]
            invoice_id = invoice["id"]

            subscription = invoice.get("subscription")
            if not subscription:
                return

            subscription_id = subscription.get("id")

            async with SessionLocal() as db:
                subscription = await crud.get_subscription_py_provider_id(
                    db, provider_id=subscription_id
                )
                await crud.update_subscription_py_provider_id(
                    db,
                    subscription_id,
                    subscription,
                )

            async with SessionLocal() as db:
                await crud.create_invoice(
                    db,
                    schemas.BillingInvoiceCreate(
                        provider_id=invoice_id,
                        subscription_provider_id=subscription.id,
                        status=invoice["status"],
                    ),
                )

        case (
            "checkout.session.async_payment_failed"
            | "checkout.session.async_payment_succeeded"
            | "checkout.session.completed"
            | "checkout.session.expired"
        ):
            session = event["data"]["object"]
            session_id = session["id"]
            await crud.update_session_by_provider_id(db, session_id, session)
