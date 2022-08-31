from typing import List, cast

from pydantic import UUID4
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import errors, models, schemas

__all__ = ["create_user", "get_user", "get_users"]


def create_user(db: Session, user: schemas.UserCreate) -> models.User:
    db_user = models.User(email=user.email, username=user.username)
    try:
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
    except IntegrityError:
        raise errors.UserAlreadyExistError()

    return db_user


def get_user(db: Session, user_id: UUID4) -> models.User | None:
    return cast(
        models.User,
        db.query(models.User).filter(models.User.id == str(user_id)).first(),
    )


def get_users(
    db: Session, skip: int = 0, limit: int = 100
) -> List[models.User]:
    return db.query(models.User).offset(skip).limit(limit).all()
