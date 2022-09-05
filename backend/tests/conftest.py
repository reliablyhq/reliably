import os
from tempfile import NamedTemporaryFile

import alembic
import psycopg2
import pytest
from async_asgi_testclient import TestClient
from faker import Faker
from fastapi import FastAPI
from sqlalchemy import create_engine

from app import create_app
from app.config import Settings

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
    DATABASE_URL="postgresql+asyncpg://test:secret@127.0.0.1:5432/test"
    OTEL_ENABLED=false
    CRYPTO_PROVIDER="none"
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
def application(settings: Settings) -> FastAPI:
    return create_app()


@pytest.fixture
def alembic_engine(settings: Settings):
    url = settings.DATABASE_URL.replace("+asyncpg", "")
    engine = create_engine(url, echo=True, future=True)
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
