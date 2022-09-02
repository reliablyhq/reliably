import uuid

from faker import Faker
from fastapi import HTTPException
import pytest

from app.organization import crud, schemas, validators
from app.database import SessionLocal


def test_unknown_org_raises_401(db: SessionLocal):
    with pytest.raises(HTTPException):
        validators.valid_org(uuid.uuid4(), db)


def test_returns_user(db: SessionLocal, fake: Faker):
    name = fake.name()
    org = crud.create_org(db, schemas.OrganizationCreate(name=name))

    o = validators.valid_org(org.id, db)
    assert o.id == org.id
    assert o.name == org.name
