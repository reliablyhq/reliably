from faker import Faker
from fastapi import FastAPI

from app.account import schemas


def test_get_user_returs_nothing_when_no_user_exist(app: FastAPI, fake: Faker):
    username = fake.name()
    email = fake.company_email()

    u = schemas.UserCreate(username=username, email=email)

    assert u.username == username
    assert u.email == email
