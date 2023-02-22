import logging
from typing import Dict

import stripe
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import organization
from app.config import get_settings
from app.dependencies.database import get_db
from app.dependencies.org import valid_org

from . import schemas

__all__ = ["router"]

router = APIRouter(prefix="/stripe")
logger = logging.getLogger(__file__)


@router.get(
    "/checkout_session",
    response_model=schemas.CheckoutSession,
    status_code=status.HTTP_200_OK,
    description="Get a Stripe checkout session",
    tags=["CheckoutSession"],
    summary="Get a Stripe checkout session",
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
    try:
        settings = get_settings()
        api_key = settings.STRIPE_API_KEY

        if not api_key:
            logger.warning("Stripe key is not set, disabling payment")
            raise HTTPException(status=status.HTTP_403_FORBIDDEN)

        logger.info(
            f"Generating Stripe checkout session for org '{org.name}' "
            f"[{str(org.id)}]"
        )

        stripe.api_key = api_key
        checkout_session = stripe.checkout.Session.create(
            line_items=[
                {
                    "price": settings.TEAM_PLAN_PRICE_ID,
                    "quantity": 1,
                },
            ],
            metadata={"org_id": org.id},
            # TODO:  probably need to include the org's main user email here
            mode="subscription",
            success_url="https://"
            + settings.HOSTNAME
            + "/billing/payment/success?session_id={CHECKOUT_SESSION_ID}",
            cancel_url="https://"
            + settings.HOSTNAME
            + "/billing/payment/failed",
        )

        logger.info(
            f"Generated Stripe checkout session for org '{org.name}' "
            f"{str(org.id)}: {checkout_session.url}"
        )

        return {"link": checkout_session.url, "err": ""}
    except Exception:
        logger.error(
            "Failed to generate a checkout session URL for stripe",
            exc_info=True,
        )
        raise HTTPException(status_code=500)


# TODO: webhook endpoint
