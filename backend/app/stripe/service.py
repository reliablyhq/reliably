from typing import Dict

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

import stripe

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
    db: AsyncSession = Depends(get_db),
    org: organization.models.Organization = Depends(valid_org),
) -> Dict[str, str]:
    try:
        checkout_session = stripe.checkout.Session.create(
            line_items=[
                {
                    'price': TEAM_PLAN_PRICE_ID,
                    'quantity': 1,
                },
            ],
            mode='subscription',
            success_url=HOSTNAME +
            '/success?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=HOSTNAME + '/cancel',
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
