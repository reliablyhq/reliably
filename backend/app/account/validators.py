from fastapi import Depends, HTTPException, status
from pydantic import UUID4
from sqlalchemy.orm import Session

from app.dependencies import get_db

from . import crud, models, schemas

__all__ = ["valid_user"]


def valid_user(
    db: Session = Depends(get_db),
    user_id: UUID4 = None,
    user: schemas.UserIdentifier = None,
) -> models.User:
    user_id = user_id or user.user_id  # type: ignore
    db_user = crud.get_user(db, user_id)
    if not db_user:
        raise HTTPException(status.HTTP_404_NOT_FOUND)
    return db_user
