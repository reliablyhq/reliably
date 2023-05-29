import os
from contextlib import contextmanager
from tempfile import NamedTemporaryFile
from weakref import WeakKeyDictionary

import alembic
import alembic.config
import psycopg2
import pytest
import respx
from _pytest.monkeypatch import MonkeyPatch
from fastapi import FastAPI
from httpx import AsyncClient, Response
from sqlalchemy import create_engine
from sqlalchemy.orm.session import close_all_sessions

from reliably_proxy.proxy import crud, models
from reliably_proxy.__main__ import create_app
from reliably_proxy.config import Settings
from reliably_proxy.database import SessionLocal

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
    def test_postgresql():
        try:
            psycopg2.connect(f"postgresql://test:secret@{docker_ip}:5432/test")
        except psycopg2.DatabaseError:
            return False
        return True

    docker_services.wait_until_responsive(
        timeout=10,
        pause=0.1,
        check=test_postgresql,
    )


@pytest.fixture
def envvars() -> bytes:
    return b"""
DATABASE_URL="postgresql+asyncpg://test:secret@localhost:5432/test"
REGISTRY_URL="https://real.com/myregistry"
PUBLIC_BASE_URL="http://example.com/myregistry"
GCP_ACCESS_TOKEN="test"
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
def application(fix_slow_fastapi_issue: None, envfile: str) -> FastAPI:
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
    close_all_sessions()


@pytest.fixture
async def client(stack_ready: None, application: FastAPI) -> AsyncClient:
    base_url = "http://127.0.0.1:8091/pypi"

    async with AsyncClient(app=application, base_url=base_url) as client:
        yield client


@pytest.fixture
async def authed(
    stack_ready: None
) -> models.Customer:
    name = "mycompany"
    token = "abc"

    await crud.add_customer(name, token)
    c = await crud.get_customer_from_credentials(name, token)
    yield c
    await crud.delete_customer(c.id)


@pytest.fixture
def mock_registry() -> None:
    @contextmanager
    def inner():
        with respx.mock(assert_all_called=False) as respx_mock:
            respx_mock.get(
                "https://real.com/myregistry/simple/mypackage/"  # noqa
            ).mock(return_value=Response(200, text="<html>https://real.com/myregistry/simple/mypackage/</html>"))

            yield respx_mock
    return inner


@pytest.fixture
def mock_registry_not_found() -> None:
    @contextmanager
    def inner():
        with respx.mock(assert_all_called=False) as respx_mock:
            respx_mock.get(
                "https://real.com/myregistry/simple/mypackage/"  # noqa
            ).mock(return_value=Response(404))

            yield respx_mock
    return inner


@pytest.fixture
def mock_registry_blob() -> None:
    @contextmanager
    def inner():
        with respx.mock(assert_all_called=False) as respx_mock:
            respx_mock.get(
                "https://real.com/myregistry/simple/mypackage/"  # noqa
            ).mock(return_value=Response(200, text="<html>https://real.com/myregistry/simple/mypackage/</html>"))

            respx_mock.get(
                "https://real.com/artifact-download/stuff"  # noqa
            ).mock(return_value=Response(200, text="blah blah blah"))

            respx_mock.get(
                "https://real.com/myregistry/simple/mypackage/stuff.whl"  # noqa
            ).mock(return_value=Response(200, headers={"location": "/artifact-download/stuff", "content-type": "application/octet-stream"}))

            yield respx_mock
    return inner
