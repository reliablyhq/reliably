from functools import lru_cache
from typing import Dict

import stripe
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import organization
from app.config import Settings
from app.dependencies.database import get_db
from app.dependencies.org import valid_org

from . import schemas

__all__ = ["router"]

router = APIRouter(prefix="/stripe")


@lru_cache()
def get_settings() -> Settings:
    return Settings()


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
    settings: Settings = Depends(get_settings),
    db: AsyncSession = Depends(get_db),
    org: organization.models.Organization = Depends(valid_org),
) -> Dict[str, str]:
    try:
        stripe.api_key = settings.STRIPE_API_KEY
        checkout_session = stripe.checkout.Session.create(
            line_items=[
                {
                    "price": settings.TEAM_PLAN_PRICE_ID,
                    "quantity": 1,
                },
            ],
            metadata={"org_id": org.id},
            # TODO:  probably need to include admin user email here
            mode="subscription",
            success_url="https://"
            + settings.HOSTNAME
            + "/success?session_id={CHECKOUT_SESSION_ID}",
            cancel_url="https://" + settings.HOSTNAME + "/cancel",
        )
        return {"link": checkout_session.url, "err": ""}
    except Exception as e:
        print(e)
        raise HTTPException(status_code=500)
        return {"link": "", "err": "error generating checkout session"}


# TODO: webhook endpoint

# TODO: consider a success endpoint that updates the subscription
# status and updates the db, then redirects the user to a Reliably
# frontend success page
