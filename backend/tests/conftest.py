import json
import os
from base64 import b64encode
from tempfile import NamedTemporaryFile
from typing import Dict, Tuple

import alembic
import itsdangerous
import psycopg2
import pytest
from async_asgi_testclient import TestClient
from authlib.oidc.core import UserInfo
from faker import Faker
from fastapi import FastAPI
from sqlalchemy import create_engine

from app import account, create_app, organization, token
from app.config import Settings
from app.database import SessionLocal

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend(request):
    return "asyncio"


@pytest.fixture(scope="session")
def dependencies(docker_ip: str, docker_services) -> None:
    def test_postgresql(dsn):
        try:
            psycopg2.connect(dsn)
        except psycopg2.DatabaseError:
            return False
        return True

    dsn = f"postgresql://test:secret@{docker_ip}:5432/test"

    docker_services.wait_until_responsive(
        timeout=60,
        pause=1,
        check=lambda: test_postgresql(dsn),
    )


@pytest.fixture
def envvars() -> bytes:
    return """
HOSTNAME="example.com"
DATABASE_URL="postgresql+asyncpg://test:secret@localhost:5432/test"
OTEL_ENABLED=false
CRYPTO_PROVIDER="none"
OAUTH_GITHUB_ENABLED="true"
OAUTH_GITHUB_CLIENT_ID="abc"
OAUTH_GITHUB_CLIENT_SECRET="xyz"
    """.strip().encode(
        "utf-8"
    )


@pytest.fixture
def envfile(envvars: bytes) -> Settings:
    with NamedTemporaryFile() as f:
        print(envvars.decode("utf-8"))
        f.write(envvars)
        f.seek(0)
        yield f.name


@pytest.fixture
def settings(envfile: str) -> Settings:
    return Settings(_env_file=envfile)


@pytest.fixture
def application(envfile: str) -> FastAPI:
    return create_app(envfile)


@pytest.fixture
def alembic_engine(settings: Settings):
    url = settings.DATABASE_URL.replace("+asyncpg", "")
    engine = create_engine(url, echo=False, future=True)
    yield engine
    engine.dispose()


@pytest.fixture
def alembic_config() -> alembic.config.Config:
    migrations_dir = os.path.join(os.getcwd(), "migrations")
    c = alembic.config.Config()
    c.set_main_option("script_location", migrations_dir)

    return c


@pytest.fixture
def init_db(alembic_engine, alembic_runner) -> None:
    """
    Ensures the db migration is executed on each test that requires the db
    """
    alembic_runner.migrate_up_to("head")
    yield
    alembic_runner.migrate_down_to("base")


@pytest.fixture
def stack_ready(
    dependencies: None, init_db: None, application: FastAPI
) -> None:
    yield


@pytest.fixture
def fake() -> Faker:
    f = Faker()
    Faker.seed(0)
    return f


@pytest.fixture
async def client(stack_ready: None, application: FastAPI) -> TestClient:
    scope = {"client": ("127.0.0.1", "8090")}

    async with TestClient(application, scope=scope) as client:
        yield client


@pytest.fixture
async def authed(
    stack_ready: None, fake: Faker
) -> Tuple[
    organization.models.Organization, account.models.User, token.models.Token
]:
    async with SessionLocal() as db:
        (
            org,
            user,
        ) = await organization.crud.create_org_and_user_from_registration(
            db,
            UserInfo(
                preferred_username=fake.name(), email=fake.company_email()
            ),
        )

        async with SessionLocal() as db:
            tc = token.schemas.TokenCreate(name="hello")
            t = await token.crud.create_token(db, org.id, user.id, tc)
            yield org, user, t


@pytest.fixture
def session_cookie(authed) -> Dict[str, str]:
    _, authed_user, _ = authed

    data = b64encode(json.dumps({"user": str(authed_user.id)}).encode("utf-8"))
    signer = itsdangerous.TimestampSigner("secret")
    s = signer.sign(data)
    return {"session": s.decode("utf-8")}
