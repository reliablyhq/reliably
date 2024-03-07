import logging
import sys
from typing import Dict, List
from urllib.parse import quote_plus, urlencode

import stripe
from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException,
    Query,
    status,
)
from opentelemetry.trace.status import Status, StatusCode
from sqlalchemy.ext.asyncio import AsyncSession

from reliably_app import account, login, organization
from reliably_app.billing import crud, models, schemas, validators
from reliably_app.config import Settings, get_settings
from reliably_app.database import SessionLocal
from reliably_app.dependencies.auth import with_user
from reliably_app.dependencies.database import get_db
from reliably_app.dependencies.org import valid_org
from reliably_app.observability import span

__all__ = ["router"]

router = APIRouter(prefix="/subscriptions")
logger = logging.getLogger(__file__)


@router.post(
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
        },
        status.HTTP_404_NOT_FOUND: {
            "model": None,
            "description": "Organization not found (in upgrade mode only)",
        },
        status.HTTP_409_CONFLICT: {
            "model": None,
            "description": "Organization name unavailable",
        },
    },
)
async def get_checkout_session(
    subscription: schemas.BillingSubscriptionCheckout,
    background_tasks: BackgroundTasks,
    user: account.models.User = Depends(with_user),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> Dict[str, str]:
    if not settings.STRIPE_API_KEY:
        logger.fatal("Stripe API key has not been set")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE)

    if not settings.STRIPE_START_PLAN_ID:
        logger.fatal("Stripe start plan id has not been set")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE)

    if not settings.STRIPE_SCALE_PLAN_ID:
        logger.fatal("Stripe scale plan id has not been set")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE)

    with span("subscription-checkout-session") as s:
        try:
            # settings = get_settings()
            api_key = settings.STRIPE_API_KEY.get_secret_value()

            if not api_key:
                s.set_status(StatusCode.ERROR, "stripe key not set")
                logger.warning("Stripe key is not set, disabling payment")
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)

            stripe.api_key = api_key

            billing_name = subscription.plan_name

            if not subscription.upgrade and not subscription.org_id:
                limits: (
                    schemas.BillingStartUpPlanLimits
                    | schemas.BillingScaleUpPlanLimits
                    | None
                ) = None  # noqa
                if billing_name == "start":
                    limits = schemas.BillingStartUpPlanLimits()
                elif billing_name == "scale":
                    limits = schemas.BillingScaleUpPlanLimits()

                try:
                    org, _, billing_plan = await login.tasks.new_org(
                        str(subscription.org_name),
                        background_tasks,
                        owner=user,
                        pending=True,
                        billing_plan=schemas.BillingPlanCreate(
                            org_id=None,
                            active=False,
                            subscription_id=None,
                            definition=schemas.BillingPlanDefinition(
                                name=billing_name, limits=limits
                            ),
                        ),
                        fail_on_duplicate_name=True,
                    )
                except organization.errors.OrgAlreadyExistError:
                    raise HTTPException(status_code=status.HTTP_409_CONFLICT)
            elif subscription.upgrade and subscription.org_id:
                org = await organization.crud.get_org(  # type: ignore
                    db, subscription.org_id
                )
                if not org:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

                if not await organization.crud.does_user_belong_to_org(
                    db, org.id, user.id  # type: ignore
                ):
                    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)

                billing_plan = await crud.get_active_plan(
                    db, org.id  # type: ignore
                )
                if (
                    not billing_plan
                    or billing_plan.definition["name"] != "start"
                ):
                    raise HTTPException(
                        status.HTTP_400_BAD_REQUEST,
                        detail={
                            "code": 400,
                            "message": (
                                "cannot upgrade from the organization's plan"
                            ),
                        },
                    )
            elif not subscription.upgrade and subscription.org_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail={
                        "code": 400,
                        "message": ("requires an organization to upgrade"),
                    },
                )

            s.set_attribute("org_id", str(org.id))
            s.set_attribute("org_name", str(org.name))
            s.set_attribute("plan_id", str(billing_plan.id))
            s.set_attribute("is_upgrade", subscription.upgrade)

            logger.info(
                f"Generating Stripe checkout session for org '{org.name}' "
                f"[{str(org.id)}]"
            )

            checkout = await crud.create_checkout_session(
                db,
                schemas.BillingCheckoutSessionCreate(org_id=org.id),
            )

            plan_id = settings.STRIPE_START_PLAN_ID.get_secret_value()
            if subscription.plan_name == "scale":
                plan_id = settings.STRIPE_SCALE_PLAN_ID.get_secret_value()

            base_url = settings.RELIABLY_DOMAIN
            if not base_url.startswith("http"):
                base_url = f"https://{base_url}"

            success_params = {
                "sid": str(checkout.id),
                "org": str(org.name),
                "orgid": str(org.id),
                "status": "success",
            }
            failure_params = success_params.copy()
            failure_params["status"] = "failed"

            success_qs = urlencode(success_params)
            failure_qs = urlencode(failure_params)

            session: stripe.checkout.Session = stripe.checkout.Session.create(
                line_items=[
                    {
                        "price": plan_id,
                        "quantity": 1,
                    },
                ],
                metadata={
                    "org_id": str(org.id),
                    "checkout_id": str(checkout.id),
                },
                mode="subscription",
                success_url=f"{base_url}/settings/organization?{success_qs}",
                cancel_url=f"{base_url}/settings/organization?{failure_qs}",
                consent_collection={"terms_of_service": "required"},
                tax_id_collection={
                    "enabled": True,
                },
                automatic_tax={
                    "enabled": True,
                },
                allow_promotion_codes=True,
                subscription_data={
                    "metadata": {
                        "org_id": str(org.id),
                        "checkout_id": str(checkout.id),
                        "plan_id": str(billing_plan.id),
                    }
                },
            )

            logger.info(
                f"Generated Stripe checkout session for org '{org.name}' "
                f"{str(org.id)}: {session.url}"
            )

            session_id = quote_plus(session.id)
            async with SessionLocal() as d:
                await crud.update_checkout_session(
                    d,
                    org.id,  # type: ignore
                    checkout.id,  # type: ignore
                    session.to_dict_recursive(),
                )

            s.set_attribute("link", session.url)  # type: ignore
            s.set_attribute("session_id", session_id)
            s.set_attribute("checkout_id", str(checkout.id))

            return {"link": session.url, "err": ""}  # type: ignore
        except HTTPException:
            raise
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
    response_model=schemas.BillingSubscriptions,
    status_code=status.HTTP_200_OK,
    description="Get the organization's subscriptions",
    tags=["Billing"],
    summary="Get the organization's subscriptions",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.BillingSubscriptions,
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
    count = await crud.count_subscriptions(db, org.id)  # type: ignore

    if not count:
        return []

    page = max((page - 1) if page is not None else 0, 0)
    limit = max(limit if limit is not None else 10, 0)

    if (limit * page) > count:
        return []

    return await crud.get_subscriptions(
        db, org.id, page=limit * page, limit=limit  # type: ignore
    )


@router.get(
    "/current",
    response_model=schemas.BillinInfo,
    status_code=status.HTTP_200_OK,
    description="Get the organization's current subscription and plan",
    tags=["Billing"],
    summary="Get the organization's current subscription and plan",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.BillinInfo,
            "description": "OK Response",
        }
    },
)
async def get_current_subscription(
    db: AsyncSession = Depends(get_db),
    org: organization.models.Organization = Depends(valid_org),
) -> schemas.BillinInfo:
    sub = await crud.get_current_subscription(db, org.id)  # type: ignore
    p = schemas.BillingPlan.model_validate(
        await crud.get_active_plan(db, org.id),  # type: ignore
        from_attributes=True,
    )
    plan_name = p.definition.name
    limits = p.definition.limits

    if plan_name == "scale":
        plan = schemas.BillinInfoPlan(
            name=plan_name,
            remaining=schemas.BillinInfoPlanRemaining(
                executions=-1,
                experiments=-1,
                members=limits.members - org.users_count,  # type: ignore
                minutes=-1,
            ),
        )
    elif plan_name == "start":
        plan = schemas.BillinInfoPlan(
            name=plan_name,
            remaining=schemas.BillinInfoPlanRemaining(
                executions=limits.executions.concurrent - org.executions_count,  # type: ignore  # noqa
                experiments=-1,
                members=limits.members - org.users_count,  # type: ignore
                minutes=limits.executions.monthly_minutes  # type: ignore
                - org.consumed_minutes,
            ),
        )
    else:
        plan = schemas.BillinInfoPlan(
            name=plan_name,
            remaining=schemas.BillinInfoPlanRemaining(
                executions=limits.executions.concurrent - org.executions_count,  # type: ignore  # noqa
                experiments=limits.experiments.custom - org.experiments_count,  # type: ignore  # noqa
                members=limits.members - org.users_count,  # type: ignore
                minutes=limits.executions.monthly_minutes  # type: ignore
                - org.consumed_minutes,
            ),
        )

    return schemas.BillinInfo(
        org_id=str(org.id),
        subscription=schemas.BillinInfoSubscription(id=sub.id) if sub else None,
        plan=plan,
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
    response_model=schemas.BillingInvoices,
    status_code=status.HTTP_200_OK,
    description="Get a subscription's invoices",
    tags=["Billing"],
    summary="Get a subscription's invoices",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.BillingInvoices,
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
