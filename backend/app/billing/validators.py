from fastapi import Depends, HTTPException, status
from pydantic import UUID4
from sqlalchemy.ext.asyncio import AsyncSession

from app import organization
from app.dependencies.database import get_db

from . import crud, models

__all__ = ["valid_subscription"]


async def valid_subscription(
    subscription_id: UUID4,
    org: organization.models.Organization = Depends(
        organization.validators.valid_org
    ),
    db: AsyncSession = Depends(get_db),
) -> models.BillingSubscription:
    if not await crud.does_subscription_belong_to_org(
        db, org.id, subscription_id  # type: ignore
    ):
        raise HTTPException(status.HTTP_404_NOT_FOUND)

    sub = await crud.get_subscription(
        db, org.id, subscription_id  # type: ignore
    )
    if not sub:  # pragma: no cover
        raise HTTPException(status.HTTP_404_NOT_FOUND)

    return sub
