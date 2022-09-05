from typing import List, cast

from pydantic import UUID4
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from . import errors, models, schemas

__all__ = ["create_user", "get_user", "get_users"]


async def create_user(
    db: AsyncSession, user: schemas.UserCreate
) -> models.User:
    db_user = models.User(email=user.email, username=user.username)
    try:
        db.add(db_user)
        await db.commit()
    except IntegrityError:
        raise errors.UserAlreadyExistError()

    return db_user


async def get_user(db: AsyncSession, user_id: UUID4) -> models.User | None:
    return cast(models.User, await db.get(models.User, str(user_id)))


async def get_users(
    db: AsyncSession, skip: int = 0, limit: int = 100
) -> List[models.User]:
    results = await db.execute(select(models.User).offset(skip).limit(limit))
    return results.scalars().all()
