import uuid

import pytest
from faker import Faker
from fastapi import HTTPException

from app.account import crud, schemas, validators
from app.database import SessionLocal


def test_unknown_user_raises_401(db: SessionLocal):
    with pytest.raises(HTTPException):
        validators.valid_user(db, user_id=uuid.uuid4())


def test_returns_user(db: SessionLocal, fake: Faker):
    username = fake.name()
    email = fake.company_email()
    user = crud.create_user(
        db, schemas.UserCreate(username=username, email=email)
    )

    u = validators.valid_user(db, user_id=user.id)
    assert u.id == user.id
    assert u.email == user.email
    assert u.username == user.username
