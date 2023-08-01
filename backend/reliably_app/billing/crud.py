from typing import Any, Dict, List

from pydantic import UUID4
from sqlalchemy import delete, desc, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from reliably_app.billing import models, schemas
from reliably_app.database import SessionLocal

__all__ = [
    "create_checkout_session",
    "delete_checkout_session",
    "get_checkout_sessions",
    "create_subscription",
    "delete_subscription",
    "count_subscriptions",
    "get_subscription",
    "does_subscription_belong_to_org",
    "get_subscriptions",
    "get_subscription_by_checkout_session_id",
    "update_subscription",
    "create_invoice",
    "delete_invoice",
    "count_invoices",
    "get_invoices",
    "create_plan",
    "get_active_plan",
]


async def create_checkout_session(
    db: AsyncSession, checkout_session: schemas.BillingCheckoutSessionCreate
) -> models.BillingCheckoutSession:
    db_session = models.BillingCheckoutSession(
        org_id=str(checkout_session.org_id),
        provider_id=checkout_session.provider_id,
        session=checkout_session.session,
    )
    db.add(db_session)
    await db.commit()
    return db_session


async def delete_checkout_session(
    db: AsyncSession, org_id: UUID4, checkout_session_id: UUID4
) -> None:
    await db.execute(
        delete(models.BillingCheckoutSession)
        .where(models.BillingCheckoutSession.org_id == str(org_id))
        .where(models.BillingCheckoutSession.id == str(checkout_session_id))
    )
    await db.commit()


async def update_checkout_session(
    db: AsyncSession,
    org_id: UUID4 | str,
    checkout_session_id: UUID4 | str,
    session: Dict[str, Any],
) -> None:
    await db.execute(
        update(models.BillingCheckoutSession)
        .where(models.BillingCheckoutSession.org_id == str(org_id))
        .where(models.BillingCheckoutSession.id == str(checkout_session_id))
        .values(session=session)
    )
    await db.commit()


async def update_session_by_provider_id(
    db: AsyncSession,
    provider_id: str,
    session: Dict[str, Any],
) -> None:
    await db.execute(
        update(models.BillingCheckoutSession)
        .where(models.BillingCheckoutSession.provider_id == provider_id)
        .values(session=session)
    )
    await db.commit()


async def get_checkout_sessions(
    db: AsyncSession, org_id: UUID4
) -> List[models.BillingCheckoutSession]:
    results = await db.execute(
        select(models.BillingCheckoutSession)
        .where(models.BillingCheckoutSession.org_id == str(org_id))
        .order_by(desc(models.BillingCheckoutSession.created_date))
    )
    return results.scalars().all()


async def create_subscription(
    db: AsyncSession, subscription: schemas.BillingSubscriptionCreate
) -> models.BillingSubscription:
    db_sub = models.BillingSubscription(
        org_id=str(subscription.org_id),
        provider_id=subscription.provider_id,
        checkout_session_id=str(subscription.checkout_session_id),
        status=subscription.status,
        period_start=subscription.period_start,
        period_end=subscription.period_end,
    )
    db.add(db_sub)
    await db.commit()
    return db_sub


async def delete_subscription(
    db: AsyncSession, org_id: UUID4, subscription_id: UUID4
) -> None:
    await db.execute(
        delete(models.BillingSubscription)
        .where(models.BillingSubscription.org_id == str(org_id))
        .where(models.BillingSubscription.id == str(subscription_id))
    )
    await db.commit()


async def count_subscriptions(db: AsyncSession, org_id: UUID4) -> int:
    return (
        await db.execute(
            select(func.count(models.BillingSubscription.id)).where(
                models.BillingSubscription.org_id == str(org_id)
            )
        )
    ).scalar_one()


async def get_subscriptions(
    db: AsyncSession, org_id: UUID4, page: int = 0, limit: int = 10
) -> List[models.BillingSubscription]:
    results = await db.execute(
        select(models.BillingSubscription)
        .where(models.BillingSubscription.org_id == str(org_id))
        .order_by(desc(models.BillingSubscription.created_date))
        .offset(page)
        .limit(limit)
    )
    return results.scalars().all()


async def get_subscription(
    db: AsyncSession,
    org_id: UUID4,
    subscription_id: UUID4,
) -> models.BillingSubscription | None:
    results = await db.execute(
        select(models.BillingSubscription)
        .where(models.BillingSubscription.org_id == str(org_id))
        .where(models.BillingSubscription.id == str(subscription_id))
    )
    return results.scalars().first()


async def get_current_subscription(
    db: AsyncSession,
    org_id: UUID4,
) -> models.BillingSubscription | None:
    results = await db.execute(
        select(models.BillingSubscription)
        .where(models.BillingSubscription.org_id == str(org_id))
        .where(
            models.BillingSubscription.id
            == select(models.BillingPlan.subscription_id)
            .where(models.BillingPlan.org_id == str(org_id))
            .where(models.BillingPlan.active.is_(True))
            .scalar_subquery()
        )
    )
    return results.scalars().first()


async def get_subscription_by_checkout_session_id(
    db: AsyncSession, org_id: UUID4, checkout_id: UUID4
) -> models.BillingSubscription | None:
    results = await db.execute(
        select(models.BillingSubscription)
        .where(models.BillingSubscription.org_id == str(org_id))
        .where(
            models.BillingSubscription.checkout_session_id == str(checkout_id)
        )
    )
    return results.scalars().first()


async def update_subscription(
    db: AsyncSession,
    subscription_id: UUID4,
    subscription: Dict[str, Any],
) -> None:
    await db.execute(
        update(models.BillingSubscription)
        .where(models.BillingSubscription.id == str(subscription_id))
        .values(provider_id=subscription["id"])
        .values(status=subscription["status"])
        .values(period_start=subscription["period_start"])
        .values(period_end=subscription["period_end"])
    )
    await db.commit()


async def mark_plan_as_active(
    db: AsyncSession,
    plan_id: UUID4,
    subscription_id: UUID4,
) -> None:
    await db.execute(
        update(models.BillingPlan)
        .where(models.BillingPlan.id == str(plan_id))
        .values(active=True)
        .values(subscription_id=str(subscription_id))
    )
    await db.commit()


async def does_subscription_belong_to_org(
    db: AsyncSession,
    org_id: UUID4,
    subscription_id: UUID4,
) -> bool:
    result = await db.execute(
        select(models.BillingSubscription)
        .where(models.BillingSubscription.id == str(subscription_id))
        .where(models.BillingSubscription.org_id == str(org_id))
    )
    return result.scalar() is not None


async def create_invoice(
    db: AsyncSession, invoice: schemas.BillingInvoiceCreate
) -> models.BillingInvoice:
    db_invoice = models.BillingInvoice(
        org_id=str(invoice.org_id),
        provider_id=invoice.provider_id,
        subscription_id=str(invoice.subscription_id),
        status=str(invoice.status),
    )
    db.add(db_invoice)
    await db.commit()
    return db_invoice


async def delete_invoice(
    db: AsyncSession, org_id: UUID4, invoice_id: UUID4
) -> None:
    await db.execute(
        delete(models.BillingInvoice)
        .where(models.BillingInvoice.org_id == str(org_id))
        .where(models.BillingInvoice.id == str(invoice_id))
    )
    await db.commit()


async def count_invoices(db: AsyncSession, org_id: UUID4) -> int:
    return (
        await db.execute(
            select(func.count(models.BillingInvoice.id)).where(
                models.BillingInvoice.org_id == str(org_id)
            )
        )
    ).scalar_one()


async def get_invoices(
    db: AsyncSession,
    org_id: UUID4,
    subscription_id: UUID4,
    page: int = 0,
    limit: int = 10,
) -> List[models.BillingInvoice]:
    results = await db.execute(
        select(models.BillingInvoice)
        .where(models.BillingInvoice.org_id == str(org_id))
        .where(models.BillingInvoice.subscription_id == str(subscription_id))
        .order_by(desc(models.BillingInvoice.created_date))
        .offset(page)
        .limit(limit)
    )
    return results.scalars().all()


async def create_plan(
    db: AsyncSession, billing_plan: schemas.BillingPlanCreate
) -> models.BillingPlan:
    sub_id: str | None = None
    if billing_plan.subscription_id:
        sub_id = str(billing_plan.subscription_id)

    db_plan = models.BillingPlan(
        org_id=str(billing_plan.org_id),
        active=billing_plan.active,
        subscription_id=sub_id,
        definition=billing_plan.definition.model_dump(),
    )
    db.add(db_plan)
    await db.commit()
    return db_plan


async def get_active_plan(
    db: AsyncSession,
    org_id: UUID4,
) -> models.BillingPlan | None:
    result = await db.execute(
        select(models.BillingPlan)
        .where(models.BillingPlan.org_id == str(org_id))
        .where(models.BillingPlan.active.is_(True))
    )
    return result.scalars().first()


async def get_plans(
    db: AsyncSession,
    org_id: UUID4,
) -> List[models.BillingPlan]:
    result = await db.execute(
        select(models.BillingPlan).where(
            models.BillingPlan.org_id == str(org_id)
        )
    )
    return result.scalars().all()


async def get_organizations_with_an_active_plan(
    db: AsyncSession,
) -> List[models.BillingPlan]:
    result = await db.execute(
        select(models.BillingPlan).where(models.BillingPlan.active.is_(True))
    )
    return result.scalars().all()


async def switch_plan(
    billing_plan: schemas.BillingPlanCreate,
) -> models.BillingPlan:
    async with SessionLocal() as db:
        await db.execute(
            update(models.BillingPlan)
            .where(models.BillingPlan.org_id == str(billing_plan.org_id))
            .where(models.BillingPlan.active.is_(True))
            .values(active=False)
        )

        sub_id: str | None = None
        if billing_plan.subscription_id:
            sub_id = str(billing_plan.subscription_id)

        db_plan = models.BillingPlan(
            org_id=str(billing_plan.org_id),
            active=billing_plan.active,
            subscription_id=sub_id,
            definition=billing_plan.definition.model_dump(),
        )
        db.add(db_plan)
        await db.commit()
        return db_plan
