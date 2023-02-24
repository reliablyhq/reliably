import logging
from typing import Dict

import stripe
from fastapi import APIRouter, Depends, HTTPException, status
from opentelemetry.trace.status import Status, StatusCode
from sqlalchemy.ext.asyncio import AsyncSession

from app import organization
from app.config import get_settings
from app.database import SessionLocal
from app.dependencies.database import get_db
from app.dependencies.org import valid_org
from app.observability import span

from . import crud, schemas

__all__ = ["router"]

router = APIRouter(prefix="/subscription")
logger = logging.getLogger(__file__)


@router.get(
    "/checkout",
    response_model=schemas.CheckoutSession,
    status_code=status.HTTP_200_OK,
    description="Get a Payment checkout session",
    tags=["Billing"],
    summary="Get a Payment checkout session",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.CheckoutSession,
            "description": "OK Response",
        }
    },
)
async def get_checkout_session(
    db: AsyncSession = Depends(get_db),
    org: organization.models.Organization = Depends(valid_org),
) -> Dict[str, str]:
    attrs = {"org_id": str(org.id)}
    with span("subscription-checkout-session", attributes=attrs) as s:
        try:
            settings = get_settings()
            api_key = settings.STRIPE_API_KEY

            if not api_key:
                s.set_status(StatusCode.ERROR, "stripe key not set")
                logger.warning("Stripe key is not set, disabling payment")
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)

            logger.info(
                f"Generating Stripe checkout session for org '{org.name}' "
                f"[{str(org.id)}]"
            )

            checkout = await crud.create_checkout_session(
                db,
                schemas.BillingCheckoutSessionCreate(org_id=org.id),
            )

            base_url = f"https://{settings.HOSTNAME}"
            stripe.api_key = api_key
            session: stripe.checkout.Session = stripe.checkout.Session.create(
                line_items=[
                    {
                        "price": settings.TEAM_PLAN_PRICE_ID,
                        "quantity": 1,
                    },
                ],
                metadata={
                    "org_id": str(org.id),
                    "checkout_id": str(checkout.id),
                },
                mode="subscription",
                success_url=f"{base_url}/billing/subscription/success?session_id={{CHECKOUT_SESSION_ID}}",  # noqa
                cancel_url=f"{base_url}/billing/subscription/failed",
                consent_collection={"terms_of_service": "required"},
                tax_id_collection={
                    "enabled": True,
                },
                payment_behavior="default_incomplete",
                automatic_tax={
                    "enabled": True,
                },
            )

            logger.info(
                f"Generated Stripe checkout session for org '{org.name}' "
                f"{str(org.id)}: {session.url}"
            )

            session_id = stripe.util.sanitize_id(session.id)
            async with SessionLocal() as d:
                await crud.update_checkout_session(
                    d,
                    checkout.id,  # type: ignore
                    session.to_dict_recursive(),
                )

            async with SessionLocal() as d:
                sub = await crud.create_subscription(
                    d,
                    schemas.BillingSubscriptionCreate(
                        org_id=org.id,
                        checkout_session_id=checkout.id,
                        provider_id=session.get("subscription"),
                    ),
                )

            s.set_attribute("link", session.url)
            s.set_attribute("session_id", session_id)
            s.set_attribute("checkout_id", str(checkout.id))
            s.set_attribute("subscription_id", str(sub.id))

            return {"link": session.url, "err": ""}
        except Exception:
            s.set_status(Status(StatusCode.ERROR))
            logger.error(
                "Failed to generate a checkout session URL for stripe",
                exc_info=True,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
