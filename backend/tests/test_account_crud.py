import uuid

import pytest
from faker import Faker

from app.account import crud, errors, schemas
from app.database import SessionLocal


def test_get_users_returns_nothing_when_no_user_exist(db: SessionLocal):
    assert crud.get_users(db) == []


def test_get_users_return_all_users(db: SessionLocal, fake: Faker):
    username = fake.name()
    email = fake.company_email()

    u = schemas.UserCreate(username=username, email=email)

    assert u.username == username
    assert u.email == email

    user = crud.create_user(db, u)
    users = crud.get_users(db)

    assert len(users) == 1
    assert users[0].id == user.id
    assert users[0].username == user.username
    assert users[0].email == user.email


def test_get_user(db: SessionLocal, fake: Faker):
    username = fake.name()
    email = fake.company_email()

    u = schemas.UserCreate(username=username, email=email)

    assert u.username == username
    assert u.email == email

    user = crud.create_user(db, u)
    fetched_user = crud.get_user(db, user.id)

    assert fetched_user.id == user.id
    assert fetched_user.username == user.username
    assert fetched_user.email == user.email


def test_get_user_returns_nothing_when_user_not_found(db: SessionLocal):
    assert crud.get_user(db, uuid.uuid4()) is None


def test_cannot_create_user_with_same_email(db: SessionLocal, fake: Faker):
    username = fake.name()
    email = fake.company_email()

    u = schemas.UserCreate(username=username, email=email)
    crud.create_user(db, u)

    username = fake.name()
    u = schemas.UserCreate(username=username, email=email)

    with pytest.raises(errors.UserAlreadyExistError):
        crud.create_user(db, u)


def test_cannot_create_user_with_same_username(db: SessionLocal, fake: Faker):
    username = fake.name()
    email = fake.company_email()

    u = schemas.UserCreate(username=username, email=email)
    crud.create_user(db, u)

    email = fake.company_email()
    u = schemas.UserCreate(username=username, email=email)

    with pytest.raises(errors.UserAlreadyExistError):
        crud.create_user(db, u)
