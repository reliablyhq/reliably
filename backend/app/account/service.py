from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import UUID4
from sqlalchemy.orm import Session

from app.dependencies import get_db

from . import crud, errors, models, schemas

__all__ = ["router"]

router = APIRouter(prefix="/user")


@router.get(
    "/",
    response_model=List[schemas.User],
    status_code=status.HTTP_200_OK,
    description="Retrieve all users",
    tags=["User"],
    summary="Retrieve all users",
    responses={
        status.HTTP_200_OK: {
            "model": List[schemas.User],
            "description": "Ok Response",
        }
    },
)
def index(db: Session = Depends(get_db)) -> List[models.User]:
    return crud.get_users(db)


@router.get(
    "/{user_id}",
    response_model=schemas.User,
    status_code=status.HTTP_200_OK,
    description="Retrieve one user by its identifier",
    tags=["User"],
    summary="Retrieve one user by its identifier",
    responses={
        status.HTTP_200_OK: {
            "model": List[schemas.User],
            "description": "Ok Response",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "User was not found",
        }
    },
)
def index(user_id: UUID4, db: Session = Depends(get_db)) -> models.User:
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND)
    return user


@router.post(
    "/",
    response_model=schemas.User,
    status_code=status.HTTP_201_CREATED,
    description="Add a new user user",
    tags=["User"],
    summary="Add a new user user",
    responses={
        status.HTTP_201_CREATED: {
            "model": schemas.User,
            "description": "Created",
        },
        status.HTTP_409_CONFLICT: {
            "model": str,
            "description": "Username and/or password already used",
        },
    },
)
def create(
    user: schemas.UserCreate, db: Session = Depends(get_db)
) -> models.User:
    try:
        return crud.create_user(db=db, user=user)
    except errors.UserAlreadyExistError:
        raise HTTPException(status.HTTP_409_CONFLICT)
