import logging
import uuid
from typing import Dict, Literal

import stripe
from fastapi import APIRouter, Depends, HTTPException, Request, status
from opentelemetry.trace.status import Status, StatusCode
from sqlalchemy.ext.asyncio import AsyncSession

from reliably_app import organization
from reliably_app.billing import crud, schemas
from reliably_app.config import Settings, get_settings
from reliably_app.database import SessionLocal
from reliably_app.dependencies.database import get_db
from reliably_app.observability import span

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
    settings: Settings = Depends(get_settings),
) -> Dict[Literal["success"], bool]:
    if settings.STRIPE_WEBHOOK_SECRET is None:
        raise ValueError("Stripe Webhook key has not been set")

    with span("billing-webhook-event", record_exception=False) as s:
        sig = request.headers.get("stripe-signature")
        if not sig:
            logger.warning("missing stripe signature header")
            s.set_status(StatusCode.ERROR, "missing signature header")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)

        payload = await request.body()
        if not payload:
            s.set_status(StatusCode.ERROR, "missing event payload")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)

        try:
            event = stripe.Webhook.construct_event(
                payload, sig, settings.STRIPE_WEBHOOK_SECRET.get_secret_value()
            )
        except Exception as x:
            s.record_exception(x)
            s.set_status(StatusCode.ERROR, "stripe signature failed")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)

        try:
            await handle_event(event)
        except Exception as x:
            logger.error("failed to handle billing event", exc_info=True)
            s.record_exception(x)
            s.set_status(Status(StatusCode.ERROR))
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        return {"success": True}


async def handle_event(event: stripe.Event) -> None:
    settings = get_settings()
    if settings.STRIPE_API_KEY is None:
        raise ValueError("Stripe API key has not been set")

    match event["type"]:
        case "invoice.paid":
            invoice = event["data"]["object"]
            invoice_id = invoice["id"]

            subscription_id = invoice.get("subscription")
            if not subscription_id:
                return

            api_key = settings.STRIPE_API_KEY.get_secret_value()
            stripe.api_key = api_key

            subscription = stripe.Subscription.retrieve(subscription_id)
            meta = subscription.get("metadata", {})

            try:
                checkout_id = uuid.UUID(meta.get("checkout_id"))
                org_id = uuid.UUID(meta.get("org_id"))
                plan_id = uuid.UUID(meta.get("plan_id"))
            except TypeError:
                logger.error(
                    f"Failed to parse UUIDs from webhook event: {event}",
                    exc_info=True,
                )
                raise ValueError("event identifiers are missing or invalid")

            async with SessionLocal() as db:
                org = await organization.crud.get_org(db, org_id)
                if not org:
                    raise ValueError(
                        "subscription refers to an organization which does "
                        "not exist"
                    )

                reason = invoice["billing_reason"]

                match reason:
                    case "subscription_create":
                        sub = await crud.create_subscription(
                            db,
                            schemas.BillingSubscriptionCreate(
                                org_id=org.id,  # type: ignore
                                checkout_session_id=checkout_id,  # type: ignore
                                status=subscription.get("status"),
                            ),
                        )
                    case "subscription_cycle":
                        sub = await crud.get_subscription_by_checkout_session_id(  # type: ignore # noqa
                            db, org_id, checkout_id
                        )
                        if not sub:
                            sub = await crud.create_subscription(
                                db,
                                schemas.BillingSubscriptionCreate(
                                    org_id=org.id,  # type: ignore
                                    checkout_session_id=checkout_id,  # type: ignore # noqa
                                    status=subscription.get("status"),
                                ),
                            )
                        else:
                            await crud.update_subscription(
                                db,
                                sub.id,  # type: ignore
                                subscription,
                            )

                        async with SessionLocal() as db:
                            await organization.crud.reset_consumed_minutes(
                                db, org.id  # type: ignore
                            )

                async with SessionLocal() as db:
                    await crud.mark_plan_as_active(
                        db, plan_id, sub.id  # type: ignore
                    )

                async with SessionLocal() as db:
                    await crud.create_invoice(
                        db,
                        schemas.BillingInvoiceCreate(
                            org_id=org.id,  # type: ignore
                            provider_id=invoice_id,
                            subscription_id=sub.id,
                            status=invoice["status"],
                        ),
                    )
        case (
            "checkout.session.completed"
            | "checkout.session.async_payment_succeeded"
        ):
            session = event["data"]["object"]
            metadata = session["metadata"]
            sub_id = metadata["checkout_id"]
            org_id = metadata["org_id"]

            async with SessionLocal() as db:
                org = await organization.crud.get_org(db, org_id)
                if not org:
                    raise ValueError(
                        "subscription refers to an organization which does "
                        "not exist"
                    )

                await crud.update_checkout_session(db, org_id, sub_id, session)

            attrs = {"org_id": str(org_id), "event": event["type"]}
            with span("organization-must-be-enabled", attributes=attrs):  # type: ignore  # noqa
                async with SessionLocal() as db:
                    await organization.crud.enable_org(db, org_id)

        case (
            "checkout.session.async_payment_failed" | "checkout.session.expired"
        ):
            session = event["data"]["object"]
            metadata = session["metadata"]
            sub_id = metadata["checkout_id"]
            org_id = metadata["org_id"]

            async with SessionLocal() as db:
                org = await organization.crud.get_org(db, org_id)
                if not org:
                    raise ValueError(
                        "subscription refers to an organization which does "
                        "not exist"
                    )

                await crud.update_checkout_session(db, org_id, sub_id, session)

            attrs = {"org_id": str(org_id), "event": event["type"]}
            with span("organization-must-be-blocked", attributes=attrs):  # type: ignore  # noqa
                async with SessionLocal() as db:
                    await organization.crud.block_org(db, org_id)
