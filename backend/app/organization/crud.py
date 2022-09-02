from typing import List, cast

from pydantic import UUID4
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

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


def create_org(
    db: Session, org: schemas.OrganizationCreate
) -> models.Organization:
    db_org = models.Organization(name=org.name)

    try:
        db.add(db_org)
        db.commit()
        db.refresh(db_org)
    except IntegrityError:
        raise errors.OrgAlreadyExistError()

    return db_org


def get_org(db: Session, org_id: UUID4) -> models.Organization:
    return cast(
        models.Organization,
        db.query(models.Organization)
        .filter(models.Organization.id == str(org_id))
        .first(),
    )


def delete_org(db: Session, org_id: UUID4) -> None:
    org = get_org(db, org_id)
    if org:
        db.delete(org)
        db.commit()


def get_org_users(db: Session, org_id: UUID4) -> List[account.models.User]:
    return (
        db.query(account.models.User)
        .filter(
            account.models.User.id.in_(
                db.query(models.OrganizationUsers.user_id).filter(
                    models.OrganizationUsers.org_id == str(org_id)
                )
            )
        )
        .all()
    )


def get_user_orgs(db: Session, user_id: UUID4) -> List[models.Organization]:
    return (
        db.query(models.Organization)
        .filter(
            models.Organization.id.in_(
                db.query(models.OrganizationUsers.org_id).filter(
                    models.OrganizationUsers.user_id == str(user_id)
                )
            )
        )
        .all()
    )


def add_user(
    db: Session, org: models.Organization, user: account.models.User
) -> None:
    db_org_user = models.OrganizationUsers(org_id=org.id, user_id=user.id)
    db.add(db_org_user)
    db.commit()


def remove_user(
    db: Session, org: models.Organization, user: account.models.User
) -> None:
    org_user = (
        db.query(models.OrganizationUsers)
        .filter(models.Organization.id == str(org.id))
        .filter(account.models.User.id == str(user.id))
        .first()
    )
    if org_user:
        db.delete(org_user)
        db.commit()
