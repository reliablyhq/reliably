import asyncio
import json
import os
from base64 import b64encode
from contextlib import contextmanager
from tempfile import NamedTemporaryFile
from typing import Dict, Tuple
from weakref import WeakKeyDictionary

import alembic
import asyncpg
import itsdangerous
import pytest
import respx
from _pytest.monkeypatch import MonkeyPatch
from authlib.oidc.core import UserInfo
from faker import Faker
from fastapi import FastAPI
from httpx import AsyncClient, Response
from sqlalchemy.ext.asyncio import async_engine_from_config

from reliably_app import account, billing, login, organization, token
from reliably_app.main import create_app
from reliably_app.config import Settings, get_settings
from reliably_app.database import SessionLocal

pytestmark = pytest.mark.anyio
FASTAPI_CLONED_TYPES_MEMO = WeakKeyDictionary()


@pytest.fixture(scope="session")
def patcher(request):
    mpatch = MonkeyPatch()
    yield mpatch
    mpatch.undo()


# prevent slow tests https://github.com/tiangolo/fastapi/issues/4644
@pytest.fixture(scope="session")
def fix_slow_fastapi_issue(patcher: MonkeyPatch) -> None:
    import fastapi.routing
    import fastapi.utils

    orig = fastapi.utils.create_cloned_field

    def patch(field, *, cloned_types=None):
        return orig(
            field,
            cloned_types=FASTAPI_CLONED_TYPES_MEMO
            if cloned_types is None
            else cloned_types,
        )

    patcher.setattr(fastapi.utils, "create_cloned_field", patch)
    patcher.setattr(fastapi.routing, "create_cloned_field", patch)


@pytest.fixture(scope="session")
def docker_compose_command():
    return "docker compose"


@pytest.fixture
def anyio_backend(request):
    return "asyncio"


@pytest.fixture(scope="session")
def dependencies(docker_ip: str, docker_services) -> None:
    async def check() -> None:
        async def test_postgresql() -> None:
            dsn = f"postgresql://test:secret@{docker_ip}:5432/test"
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
            
            await asyncio.sleep(1)
            count += 1
    
    loop = asyncio.get_event_loop()
    loop.run_until_complete(check())


@pytest.fixture
def envvars() -> bytes:
    return b"""RELIABLY_DOMAIN="example.com"
LOG_STDOUT=1
DATABASE_URL="postgresql+asyncpg://test:secret@localhost:5432/test"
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
"""


@pytest.fixture
def envfile(envvars: bytes) -> Settings:
    with NamedTemporaryFile() as f:
        f.write(envvars)
        f.seek(0)
        yield f.name


@pytest.fixture
def settings(envfile: str) -> Settings:
    return Settings(_env_file=envfile)


@pytest.fixture
def application(fix_slow_fastapi_issue: None, envfile: str, settings: Settings) -> FastAPI:
    app = create_app(envfile)
    try:
        app.dependency_overrides[get_settings] = lambda: settings
        yield app
    finally:
        app.dependency_overrides.pop(get_settings, None)


@pytest.fixture
async def alembic_engine(settings: Settings):
    url = settings.DATABASE_URL
    engine = async_engine_from_config({
        "sqlalchemy.url": url,
        "sqlalchemy.echo": False,
        "sqlalchemy.future": True
    })
    yield engine
    await engine.dispose()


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
