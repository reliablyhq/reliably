from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from . import models, schemas

__all__ = [
    "create_payment",
    "get_payment_by_session_id",
]


async def create_payment(
    db: AsyncSession, payment: schemas.PaymentCreate
) -> models.Payment:
    db_payment = models.Payment(org_id=payment.org_id, payload=payment.payload)
    db.add(db_payment)
    await db.commit()
    return db_payment


async def get_payment_by_session_id(
    db: AsyncSession, session_id: str
) -> models.Payment | None:
    results = await db.execute(
        select(models.Payment).where(
            models.Payment.payload["id"].astext == session_id
        )
    )

    return results.scalar()
