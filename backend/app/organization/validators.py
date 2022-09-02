from fastapi import Depends, HTTPException, status
from pydantic import UUID4
from sqlalchemy.orm import Session

from app.dependencies import get_db

from . import crud, models

__all__ = ["valid_org"]


def valid_org(
    org_id: UUID4, db: Session = Depends(get_db)
) -> models.Organization:
    org = crud.get_org(db, org_id)
    if not org:
        raise HTTPException(status.HTTP_404_NOT_FOUND)
    return org
