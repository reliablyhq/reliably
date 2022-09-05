from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import account
from app.dependencies import get_db

from . import crud, errors, models, schemas, validators

__all__ = ["router"]

router = APIRouter(prefix="/organization")


@router.get(
    "/",
    response_model=List[schemas.Organization],
    status_code=status.HTTP_200_OK,
    description="Retrieve all the organizations of the authenticated user",
    tags=["Organization"],
    summary="Retrieve organizations",
    responses={
        status.HTTP_200_OK: {
            "model": List[schemas.Organization],
            "description": "Ok Response",
        }
    },
)
async def index(
    db: AsyncSession = Depends(get_db),
) -> List[models.Organization]:
    return []


@router.get(
    "/{org_id}",
    response_model=schemas.Organization,
    status_code=status.HTTP_200_OK,
    description="Retrieve one organization by its identifier",
    tags=["User"],
    summary="Retrieve one organization by its identifier",
    responses={
        status.HTTP_200_OK: {
            "model": schemas.Organization,
            "description": "Ok Response",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Organization was not found",
        },
    },
)
async def get(
    org: models.Organization = Depends(validators.valid_org),
) -> models.Organization:
    return org


@router.post(
    "/",
    response_model=schemas.Organization,
    status_code=status.HTTP_201_CREATED,
    description="Add a new user organization",
    tags=["Organization"],
    summary="Add a new organization",
    responses={
        status.HTTP_201_CREATED: {
            "model": schemas.Organization,
            "description": "Created",
        },
        status.HTTP_409_CONFLICT: {
            "model": str,
            "description": "Name already used",
        },
    },
)
async def create(
    org: schemas.OrganizationCreate, db: AsyncSession = Depends(get_db)
) -> models.Organization:
    try:
        return await crud.create_org(db=db, org=org)
    except errors.OrgAlreadyExistError:
        raise HTTPException(status.HTTP_409_CONFLICT)


@router.get(
    "/{org_id}/users",
    response_model=List[account.schemas.User],
    status_code=status.HTTP_200_OK,
    description="Retrieve all users of the organization",
    tags=["User", "Organization"],
    summary="Retrieve organization's users",
    responses={
        status.HTTP_200_OK: {
            "model": List[account.schemas.User],
            "description": "Ok Response",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Organization was not found",
        },
    },
)
async def get_users(
    org: models.Organization = Depends(validators.valid_org),
    db: AsyncSession = Depends(get_db),
) -> List[account.models.User]:
    return await crud.get_org_users(db, org.id)  # type: ignore


@router.post(
    "/{org_id}/users",
    response_model=None,
    status_code=status.HTTP_200_OK,
    description="Add an user to an organization",
    tags=["User", "Organization"],
    summary="Add an user to an organization",
    responses={
        status.HTTP_200_OK: {
            "model": None,
            "description": "Ok Response",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Organization or user was not found",
        },
    },
)
async def add_user(
    user: account.models.User = Depends(account.validators.valid_user),
    org: models.Organization = Depends(validators.valid_org),
    db: AsyncSession = Depends(get_db),
) -> None:
    await crud.add_user(db, org, user)


@router.delete(
    "/{org_id}/users/{user_id}",
    response_model=None,
    status_code=status.HTTP_200_OK,
    description="Remove an user from an organization",
    tags=["User", "Organization"],
    summary="Remove an user from an organization",
    responses={
        status.HTTP_200_OK: {
            "model": None,
            "description": "Ok Response",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Organization or user was not found",
        },
    },
)
async def remove_user(
    user: account.models.User = Depends(account.validators.valid_user),
    org: models.Organization = Depends(validators.valid_org),
    db: AsyncSession = Depends(get_db),
) -> None:
    await crud.remove_user(db, org, user)
