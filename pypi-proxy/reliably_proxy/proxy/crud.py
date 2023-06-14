from pydantic import UUID4
from sqlalchemy import delete, insert, select

from reliably_proxy.database import SessionLocal
from reliably_proxy.proxy import models

__all__ = ["add_customer", "get_customer_from_credentials"]


async def add_customer(name: str, token: str, scope: str | None = None) -> None:
    async with SessionLocal() as db:  # type: ignore
        await db.execute(
            insert(models.Customer).values(
                name=name, token=token, scope=scope, definition={}
            )
        )
        await db.commit()


async def delete_customer(customer_id: UUID4) -> None:
    async with SessionLocal() as db:  # type: ignore
        await db.execute(
            delete(models.Customer).where(
                models.Customer.id == str(customer_id)
            )
        )
        await db.commit()


async def get_customer_from_credentials(
    name: str, token: str
) -> models.Customer | None:
    async with SessionLocal() as db:  # type: ignore
        return (
            (
                await db.execute(
                    select(models.Customer)
                    .where(models.Customer.name == name)
                    .where(models.Customer.token == token)
                )
            )
            .scalars()
            .first()
        )
