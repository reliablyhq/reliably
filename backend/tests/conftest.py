from tempfile import NamedTemporaryFile

import pytest
from faker import Faker
from fastapi import FastAPI

from app import create_app
from app.config import Settings


@pytest.fixture
def envvars() -> bytes:
    return """
    HOSTNAME="example.com"
    DATABASE_URL="postgresql://test:secret@localhost:5432/test"
    OTEL_ENABLED=false
    """.replace(
        "    ", ""
    ).encode(
        "utf-8"
    )


@pytest.fixture
def settings(envvars: bytes) -> Settings:
    with NamedTemporaryFile() as f:
        f.write(envvars)
        f.seek(0)
        return Settings(_env_file=f.name)


@pytest.fixture
def app(settings: Settings) -> FastAPI:
    return create_app()


@pytest.fixture
def fake() -> Faker:
    f = Faker()
    Faker.seed(0)
    return f
