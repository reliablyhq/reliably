from typing import Any, Dict, List

from pydantic import UUID4
from sqlalchemy import delete, desc, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from . import models, schemas

__all__ = [
    "create_payment",
    "delete_payment",
    "update_payment",
    "update_payment_by_session_id",
]


async def create_payment(
    db: AsyncSession, payment: schemas.PaymentCreate
) -> models.Payment:
    db_payment = models.Payment(
        org_id=str(payment.org_id), session=payment.session
    )
    db.add(db_payment)
    await db.commit()
    return db_payment


async def delete_payment(
    db: AsyncSession, org_id: UUID4, payment_id: UUID4
) -> None:
    await db.execute(
        delete(models.Payment)
        .where(models.Payment.org_id == str(org_id))
        .where(models.Payment.id == str(payment_id))
    )
    await db.commit()


async def count_payments(db: AsyncSession, org_id: UUID4) -> int:
    return (
        await db.execute(
            select(func.count(models.Payment.id)).where(
                models.Payment.org_id == str(org_id)
            )
        )
    ).scalar_one()


async def get_payments(
    db: AsyncSession, org_id: UUID4, page: int = 0, limit: int = 10
) -> List[models.Payment]:
    results = await db.execute(
        select(models.Payment)
        .where(models.Payment.org_id == str(org_id))
        .order_by(desc(models.Payment.created_date))
        .offset(page)
        .limit(limit)
    )
    return results.scalars().all()


async def update_payment(
    db: AsyncSession,
    payment_id: UUID4,
    session_id: str,
    session: Dict[str, Any],
) -> None:
    await db.execute(
        update(models.Payment)
        .where(models.Payment.id == str(payment_id))
        .values(session=session, session_id=session_id)
    )
    await db.commit()


async def update_payment_by_session_id(
    db: AsyncSession,
    session_id: str,
    session: Dict[str, Any],
) -> None:
    await db.execute(
        update(models.Payment)
        .where(models.Payment.session_id == session_id)
        .values(session=session)
    )
    await db.commit()
