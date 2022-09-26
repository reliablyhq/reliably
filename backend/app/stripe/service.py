import sys
from typing import Dict, List

from fastapi import APIRouter, Body, Depends, HTTPException, Query, status
from pydantic import UUID4
from sqlalchemy.ext.asyncio import AsyncSession

import stripe

from app import organization
from app.dependencies.database import get_db
from app.dependencies.org import valid_org

from . import crud, models, schemas

__all__ = ["router"]

router = APIRouter(prefix="/stripe")


@router.get(
    "checkoutsession",
    response_model=schemas.CheckoutSession,
    status_code=status.HTTP_200_OK,
    description="Get a Stripe checkout session",
    tags=["CheckoutSession"],
    summary="Get a Stripe checkout session",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.CheckoutSession,
            "description": "Ok Response",
        }
    },
)
async def get_checkout_session(
    db: AsyncSession = Depends(get_db),
    org: organization.models.Organization = Depends(valid_org),
) -> Dict[str, str ]:
        try:

        checkout_session = stripe.checkout.Session.create(
            line_items=[
                {
                    'price': BUSINESS_PLAN_PRICE_ID,
                    'quantity': 1,
                },
            ],
            mode='subscription',
            success_url=BASE_DOMAIN +
            '/success.html?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=BASE_DOMAIN + '/cancel.html',
        )
        return redirect(checkout_session.url, code=303)
    except Exception as e:
        print(e)
        return {
            "link": "",
            "err": "error generating checkout session"
        }, 500