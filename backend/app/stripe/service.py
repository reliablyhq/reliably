from typing import Dict

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

import stripe
from app.config import Settings

from app import organization
from app.dependencies.database import get_db
from app.dependencies.org import valid_org

from . import schemas

__all__ = ["router"]

router = APIRouter(prefix="/stripe")


@router.get(
    "checkout_session",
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
    settings: Settings,
    db: AsyncSession = Depends(get_db),
    org: organization.models.Organization = Depends(valid_org),
) -> Dict[str, str]:
    try:
        checkout_session = stripe.checkout.Session.create(
            line_items=[
                {
                    'price': settings.TEAM_PLAN_PRICE_ID,
                    'quantity': 1,
                },
            ],
            mode='subscription',
            success_url=settings.HOSTNAME +
            '/success?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=settings.HOSTNAME + '/cancel',
        )
        return {
            "link": checkout_session.url,
            "err": ""
        }, 200
    except Exception as e:
        print(e)
        return {
            "link": "",
            "err": "error generating checkout session"
        }, 500
