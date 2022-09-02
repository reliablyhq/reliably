import uuid

import pytest
from faker import Faker

from app.account import crud as account_crud
from app.account import schemas as account_schemas
from app.database import SessionLocal
from app.organization import crud, errors, schemas


def test_get_user_organizations(db: SessionLocal, fake: Faker):
    username = fake.name()
    email = fake.company_email()
    u = account_schemas.UserCreate(username=username, email=email)

    name = fake.company()
    o = schemas.OrganizationCreate(name=name)

    user = account_crud.create_user(db, u)
    org = crud.create_org(db, o)

    orgs = crud.get_user_orgs(db, user.id)
    assert len(orgs) == 0

    crud.add_user(db, org, user)

    orgs = crud.get_user_orgs(db, user.id)
    assert len(orgs) == 1
    assert orgs[0].id == org.id


def test_get_org_users(db: SessionLocal, fake: Faker):
    username = fake.name()
    email = fake.company_email()
    u1 = account_schemas.UserCreate(username=username, email=email)

    username = fake.name()
    email = fake.company_email()
    u2 = account_schemas.UserCreate(username=username, email=email)

    username = fake.name()
    email = fake.company_email()
    u3 = account_schemas.UserCreate(username=username, email=email)

    name = fake.company()
    o1 = schemas.OrganizationCreate(name=name)

    name = fake.company()
    o2 = schemas.OrganizationCreate(name=name)

    user1 = account_crud.create_user(db, u1)
    user2 = account_crud.create_user(db, u2)
    user3 = account_crud.create_user(db, u3)
    org1 = crud.create_org(db, o1)
    org2 = crud.create_org(db, o2)

    crud.add_user(db, org1, user1)
    crud.add_user(db, org1, user3)
    crud.add_user(db, org2, user2)

    users = crud.get_org_users(db, org1.id)
    assert len(users) == 2

    users = crud.get_org_users(db, org2.id)
    assert len(users) == 1

    crud.remove_user(db, org1, user1)
    users = crud.get_org_users(db, org1.id)
    assert len(users) == 1


def test_create_org(db: SessionLocal, fake: Faker):
    name = fake.company()
    o = schemas.OrganizationCreate(name=name)

    org = crud.create_org(db, o)
    assert org is not None
    assert org.name == name


def test_delete_org(db: SessionLocal, fake: Faker):
    name = fake.company()
    o = schemas.OrganizationCreate(name=name)

    org = crud.create_org(db, o)
    assert org is not None
    assert org.name == name

    crud.delete_org(db, org.id)
    assert crud.get_org(db, org.id) is None


def __test_get_user_returns_nothing_when_user_not_found(db: SessionLocal):
    assert crud.get_user(db, uuid.uuid4()) is None


def test_cannot_create_org_with_same_name(db: SessionLocal, fake: Faker):
    name = fake.company()
    o = schemas.OrganizationCreate(name=name)
    crud.create_org(db, o)

    with pytest.raises(errors.OrgAlreadyExistError):
        crud.create_org(db, o)
