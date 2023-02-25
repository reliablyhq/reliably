import logging
import sys
from typing import Dict, List

import stripe
from fastapi import APIRouter, Depends, HTTPException, Query, status
from opentelemetry.trace.status import Status, StatusCode
from sqlalchemy.ext.asyncio import AsyncSession

from app import organization
from app.config import get_settings
from app.database import SessionLocal
from app.dependencies.database import get_db
from app.dependencies.org import valid_org
from app.observability import span

from . import crud, models, schemas, validators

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
            stripe.api_key = api_key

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
                automatic_tax={
                    "enabled": True,
                },
                subscription_data={
                    "metadata": {
                        "org_id": str(org.id),
                        "checkout_id": str(checkout.id),
                    }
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
                    org.id,  # type: ignore
                    checkout.id,  # type: ignore
                    session.to_dict_recursive(),
                )

            s.set_attribute("link", session.url)
            s.set_attribute("session_id", session_id)
            s.set_attribute("checkout_id", str(checkout.id))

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


@router.get(
    "/",
    response_model=List[schemas.BillingSubscription],
    status_code=status.HTTP_200_OK,
    description="Get the organization's subscriptions",
    tags=["Billing"],
    summary="Get the organization's subscriptions",
    responses={
        status.HTTP_200_OK: {
            "model": List[schemas.BillingSubscription],
            "description": "OK Response",
        }
    },
)
async def get_subscriptions(
    page: int | None = Query(1, ge=1, le=sys.maxsize),
    limit: int | None = Query(10, gt=0, le=10),
    db: AsyncSession = Depends(get_db),
    org: organization.models.Organization = Depends(valid_org),
) -> List[models.BillingSubscription]:
    return await crud.get_subscriptions(
        db, org.id, page - 1, limit  # type: ignore
    )


@router.get(
    "/{subscription_id}",
    response_model=schemas.BillingSubscription,
    status_code=status.HTTP_200_OK,
    description="Get a subscription",
    tags=["Billing"],
    summary="Get a subscription",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.BillingSubscription,
            "description": "OK Response",
        }
    },
)
async def get_subscription(
    sub: models.BillingSubscription = Depends(validators.valid_subscription),
    db: AsyncSession = Depends(get_db),
    org: organization.models.Organization = Depends(valid_org),
) -> models.BillingSubscription:
    return sub


@router.get(
    "/{subscription_id}/invoices",
    response_model=List[schemas.BillingInvoice],
    status_code=status.HTTP_200_OK,
    description="Get a subscription's invoices",
    tags=["Billing"],
    summary="Get a subscription's invoices",
    responses={
        status.HTTP_200_OK: {
            "model": List[schemas.BillingInvoice],
            "description": "OK Response",
        }
    },
)
async def get_subscription_invoices(
    page: int | None = Query(1, ge=1, le=sys.maxsize),
    limit: int | None = Query(10, gt=0, le=10),
    sub: schemas.BillingSubscription = Depends(validators.valid_subscription),
    db: AsyncSession = Depends(get_db),
    org: organization.models.Organization = Depends(valid_org),
) -> List[models.BillingInvoice]:
    return await crud.get_invoices(
        db, org.id, sub.id, page - 1, limit  # type: ignore
    )
