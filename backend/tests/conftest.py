import asyncio
import json
import os
import random
from base64 import b64encode
from contextlib import contextmanager
from tempfile import NamedTemporaryFile
from typing import Dict, Iterator, Tuple

import alembic
import asyncpg
import docker
import itsdangerous
import pytest
import pytest_alembic
import respx
from _pytest.monkeypatch import MonkeyPatch
from authlib.oidc.core import UserInfo
from faker import Faker
from fastapi import FastAPI
from httpx import AsyncClient, Response
from pytest_alembic.config import Config
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_engine_from_config, AsyncEngine

from reliably_app import account, agent, billing, login, organization, token
from reliably_app.main import create_app
from reliably_app.config import Settings, get_settings
from reliably_app.database import SessionLocal, meta

pytestmark = pytest.mark.anyio


@pytest.fixture(scope="session")
def patcher(request):
    mpatch = MonkeyPatch()
    yield mpatch
    mpatch.undo()


@pytest.fixture(scope="session")
def db_port() -> int:
    return random.randint(5433, 5450)


@pytest.fixture(scope="session", params=[
    pytest.param(('asyncio', {'use_uvloop': True}), id='asyncio+uvloop'),
])
def anyio_backend(request):
    return request.param


# Wait for the container to start
async def check(port: int) -> None:
    async def test_postgresql() -> None:
        dsn = f"postgresql://test:secret@127.0.0.1:{port}/test"
        try:
            c = await asyncpg.connect(dsn, timeout=1)
            await c.close()
            return True
        except Exception:
            return False

    count = 0
    while count <= 10:
        if await test_postgresql():
            return
        
        await asyncio.sleep(0.3)
        count += 1


def _create_container(db_port: int) -> None:
    client = docker.from_env()
    container = client.containers.run(
        image="postgres:14",
        auto_remove=True,
        environment=dict(
            POSTGRES_PASSWORD="secret",
            POSTGRES_USER="test",
            POSTGRES_DB="test"
        ),
        name=f"test_{db_port}",
        ports={"5432/tcp": ("127.0.0.1", db_port)},
        detach=True,
        remove=True,
    )

    return container


@pytest.fixture(scope="session")
async def dependencies(db_port: int):
    container = await asyncio.to_thread(_create_container, db_port)
    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(check(db_port))

        yield
    finally:
        await asyncio.to_thread(container.stop)


@pytest.fixture(scope="session")
def envvars(db_port: int) -> bytes:
    return f"""RELIABLY_DOMAIN="example.com"
APPLICATION_LOG_STDOUT=1
DATABASE_URL="postgresql+asyncpg://test:secret@localhost:{db_port}/test"
OTEL_ENABLED=false
CRYPTO_PROVIDER="cryptography"
CRYPTO_CRYPTOGRAPHY_SECRET_KEY="15kdIS1qZax5IKes+9MIdEtLpSKio27wF5Wi3a5lCdY="
OAUTH_GITHUB_ENABLED="true"
OAUTH_GITHUB_CLIENT_ID="abc"
OAUTH_GITHUB_CLIENT_SECRET="xyz"
STRIPE_START_PLAN_ID=price_1LmFFbJI6ggorXL1zC4qiu4t
STRIPE_SCALE_PLAN_ID=price_1LmFFbJI6ggorXL1zC4qiu4t
STRIPE_API_KEY=""
FEATURE_CLOUD_DEPLOYMENT="true"
FEATURE_LOGIN_EMAIL="true"
DEPLOYMENT_STRATEGY="gcp"
ENVIRONMENT_STORE_STRATEGY="gcp"
ON_PREMISE="false"
STRIPE_WEBHOOK_SECRET="secret"
""".encode("utf-8")


@pytest.fixture(scope="session")
def envfile(envvars: bytes) -> Settings:
    with NamedTemporaryFile() as f:
        f.write(envvars)
        f.seek(0)
        yield f.name


@pytest.fixture(scope="session")
def settings(envfile: str) -> Settings:
    return Settings(_env_file=envfile)


@pytest.fixture(scope="session")
def application(envfile: str) -> FastAPI:
    app = create_app(envfile)
    return app


@pytest.fixture(scope="session")
async def alembic_engine(settings: Settings) -> Iterator[AsyncEngine]:
    url = str(settings.DATABASE_URL)
    engine = async_engine_from_config({
        "sqlalchemy.url": url,
        "sqlalchemy.echo": False,
        "sqlalchemy.future": True
    })
    yield engine
    await engine.dispose()


@pytest.fixture(scope="session")
def alembic_config() -> alembic.config.Config:
    migrations_dir = os.path.join(os.getcwd(), "migrations")
    c = alembic.config.Config()
    c.set_main_option("script_location", migrations_dir)

    return c


@pytest.fixture(scope="session")
def alembic_runner(alembic_config, alembic_engine):
    config = Config.from_raw_config(alembic_config)
    with pytest_alembic.runner(config=config, engine=alembic_engine) as runner:
        yield runner


@pytest.fixture(scope="session")
def init_db(alembic_engine, alembic_runner) -> None:
    """
    Ensures the db migration is executed on each test that requires the db
    """
    alembic_runner.migrate_up_to("head")
    yield
    alembic_runner.migrate_down_to("base")


@pytest.fixture
async def stack_ready(
    dependencies: None, init_db: None, application: FastAPI
) -> None:
    yield

    async with application.db_engine.connect() as connection:
        query = text('TRUNCATE {} RESTART IDENTITY;'.format(
                ','.join(table.name 
                        for table in reversed(meta.sorted_tables))))
        await connection.execute(query)
        await connection.commit()

    SessionLocal.close_all()


@pytest.fixture
def fake() -> Faker:
    f = Faker()
    Faker.seed(0)
    return f


@pytest.fixture
async def client(stack_ready: None, application: FastAPI) -> AsyncClient:
    base_url = "http://127.0.0.1:8090"

    async with AsyncClient(app=application, base_url=base_url) as client:
        yield client


@pytest.fixture
def mock_cloud_resources_creation() -> None:
    @contextmanager
    def inner():
        with respx.mock(assert_all_called=False) as respx_mock:
            respx_mock.get(
                url__regex="http://metadata.google.internal/computeMetadata/v1/instance*"  # noqa
            ).mock(return_value=Response(200, json={"access_token": "abc"}))

            respx_mock.get(
                "http://metadata.google.internal/computeMetadata/v1/project/project-id"  # noqa
            ).mock(return_value=Response(200, text="myproject"))

            respx_mock.get(
                "http://metadata.google.internal/computeMetadata/v1/project/numeric-project-id"  # noqa
            ).mock(return_value=Response(200, text="123456"))

            respx_mock.post(
                url__regex=r"https://cloudresourcemanager.googleapis.com/v1/projects/.*:getIamPolicy"  # noqa
            ).mock(return_value=Response(200, json={"bindings": []}))

            respx_mock.post(
                url__regex=r"https://.*.googleapis.com/.*"  # noqa
            ).mock(return_value=Response(200, json={}))

            respx_mock.get(
                url__regex=r"https://.*.googleapis.com/.*"  # noqa
            ).mock(return_value=Response(200, json={}))

            yield respx_mock
    return inner


@pytest.fixture
async def authed(
    stack_ready: None, fake: Faker
) -> Tuple[
    organization.models.Organization, account.models.User, token.models.Token
]:
    name = fake.name()
    org, user, _ = await login.tasks.new_org(
        name=name,
        info=UserInfo(
            preferred_username=name, email=fake.company_email()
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


@pytest.fixture
async def in_a_paid_plan(authed: None) -> None:
    authed_org, _, _ = authed

    await billing.crud.switch_plan(
        billing.schemas.BillingPlanCreate(
            org_id=authed_org.id,  # type: ignore
            active=True,
            definition=billing.schemas.BillingPlanDefinition(
                name="start",
                limits=billing.schemas.BillingStartUpPlanLimits(),
            ),
        ),
    )


@pytest.fixture
async def agent_token(authed) -> str:
    authed_org, authed_user, _ = authed

    async with SessionLocal() as db:
        agt = await agent.crud.get_from_real_user_id(db, authed_org.id, authed_user.id)
        tk = await token.crud.get_tokens(db, authed_org.id, agt.user_id, limit=1)
        return tk[0].token.decode('utf-8')
