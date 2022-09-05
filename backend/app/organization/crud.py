from typing import List, cast

from pydantic import UUID4
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app import account

from . import errors, models, schemas

__all__ = [
    "create_org",
    "get_org",
    "delete_org",
    "add_user",
    "get_org_users",
    "remove_user",
    "get_user_orgs",
]


async def create_org(
    db: AsyncSession, org: schemas.OrganizationCreate
) -> models.Organization:
    db_org = models.Organization(name=org.name)

    try:
        db.add(db_org)
        await db.commit()
    except IntegrityError:
        raise errors.OrgAlreadyExistError()

    return db_org


async def get_org(db: AsyncSession, org_id: UUID4) -> models.Organization:
    return cast(
        models.Organization, await db.get(models.Organization, str(org_id))
    )


async def delete_org(db: AsyncSession, org_id: UUID4) -> None:
    await db.execute(
        delete(models.Organization).where(models.Organization.id == org_id)
    )
    await db.commit()


async def get_org_users(
    db: AsyncSession, org_id: UUID4
) -> List[account.models.User]:
    return (
        (
            await db.execute(
                select(account.models.User).filter(
                    account.models.User.id.in_(
                        select(models.OrganizationUsers.user_id).filter(
                            models.OrganizationUsers.org_id == str(org_id)
                        )
                    )
                )
            )
        )
        .scalars()
        .all()
    )


async def get_user_orgs(
    db: AsyncSession, user_id: UUID4
) -> List[models.Organization]:
    return (
        (
            await db.execute(
                select(models.Organization).filter(
                    models.Organization.id.in_(
                        select(models.OrganizationUsers.org_id).filter(
                            models.OrganizationUsers.user_id == str(user_id)
                        )
                    )
                )
            )
        )
        .scalars()
        .all()
    )


async def add_user(
    db: AsyncSession, org: models.Organization, user: account.models.User
) -> None:
    db_org_user = models.OrganizationUsers(org_id=org.id, user_id=user.id)
    db.add(db_org_user)
    await db.commit()


async def remove_user(
    db: AsyncSession, org: models.Organization, user: account.models.User
) -> None:
    await db.execute(
        delete(models.OrganizationUsers)
        .where(models.OrganizationUsers.org_id == str(org.id))
        .where(models.OrganizationUsers.user_id == str(user.id))
    )
    await db.commit()
