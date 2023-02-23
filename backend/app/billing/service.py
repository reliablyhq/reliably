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

router = APIRouter(prefix="/payment")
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
    with span("payment-checkout-session", attributes=attrs) as s:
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

            payment = await crud.create_payment(
                db,
                schemas.PaymentCreate(org_id=org.id),
            )

            client_ref = f"{payment.reference}".rjust(6, "0")

            base_url = f"https://{settings.HOSTNAME}"
            stripe.api_key = api_key
            session: stripe.checkout.Session = stripe.checkout.Session.create(
                line_items=[
                    {
                        "price": settings.TEAM_PLAN_PRICE_ID,
                        "quantity": 1,
                    },
                ],
                client_reference_id=client_ref,
                metadata={"org_id": org.id, "payment_id": str(payment.id)},
                mode="subscription",
                success_url=f"{base_url}/billing/payment/success?session_id={{CHECKOUT_SESSION_ID}}",  # noqa
                cancel_url=f"{base_url}/billing/payment/failed",
                consent_collection={"terms_of_service": "required"},
                tax_id_collection={
                    "enabled": True,
                },
                automatic_tax={
                    "enabled": True,
                },
                expand=["latest_invoice"],
            )

            logger.info(
                f"Generated Stripe checkout session for org '{org.name}' "
                f"{str(org.id)}: {session.url}"
            )

            session_id = stripe.util.sanitize_id(session.id)
            async with SessionLocal() as d:
                await crud.update_payment(
                    d,
                    payment.id,  # type: ignore
                    session_id,
                    session.to_dict_recursive(),
                )

            s.set_attribute("session_id", session_id)
            s.set_attribute("link", session.url)
            s.set_attribute("payment_id", str(payment.id))
            s.set_attribute("payment_reference", client_ref)

            return {"link": session.url, "err": ""}
        except Exception:
            s.set_status(Status(StatusCode.ERROR))
            logger.error(
                "Failed to generate a checkout session URL for stripe",
                exc_info=True,
            )
            async with SessionLocal() as d:
                await crud.delete_payment(d, org.id, payment.id)  # type: ignore
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
