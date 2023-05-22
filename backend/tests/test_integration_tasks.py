from datetime import datetime
import re
import uuid
from contextlib import contextmanager

import pytest
import respx
from faker import Faker
from httpx import Response

from reliably_app import environment
from reliably_app.integration import errors, schemas, tasks


@contextmanager
def mock_gcp_calls(
    with_delete: bool = False,
    with_error_on_gcp_metadata: bool = False,
    with_error_on_secret_version_creation: bool = False,
) -> None:
    with respx.mock() as respx_mock:

        if with_error_on_gcp_metadata:
            respx_mock.get(
                "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token"  # noqa
            ).mock(return_value=Response(400, text="no token"))
        else:
            respx_mock.get(
                "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token"  # noqa
            ).mock(return_value=Response(200, json={"access_token": "abc"}))

            respx_mock.get(
                "http://metadata.google.internal/computeMetadata/v1/project/project-id"  # noqa
            ).mock(return_value=Response(200, text="my-project"))

            respx_mock.post(
                url__startswith="https://secretmanager.googleapis.com/v1/projects/my-project/secrets?secretId=",  # noqa
            ).mock(return_value=Response(200, json={}))

            if not with_error_on_secret_version_creation:
                respx_mock.post(
                    re.compile(
                        r"https://secretmanager.googleapis.com/v1/projects/my-project/secrets/(?P<secret_name>.*):addVersion",  # noqa
                    )
                ).mock(return_value=Response(200, json={}))
            else:
                respx_mock.post(
                    re.compile(
                        r"https://secretmanager.googleapis.com/v1/projects/my-project/secrets/(?P<secret_name>.*):addVersion",  # noqa
                    )
                ).mock(return_value=Response(400, text="boom"))

            if with_delete:
                respx_mock.delete(
                    re.compile(
                        r"https://secretmanager.googleapis.com/v1/projects/my-project/secrets/(?P<secret_name>.*)",  # noqa
                    )
                ).mock(return_value=Response(200, json={}))

        yield respx_mock


@pytest.mark.anyio
async def test_store_integration_secrets_requires_an_environment(stack_ready, fake: Faker) -> None:
    with mock_gcp_calls():
        i = schemas.IntegrationFull(
                id=uuid.uuid4(),
                org_id=uuid.uuid4(),
                name=fake.name(),
                provider="slack",
                vendor=None,
                environment=environment.schemas.Environment(
                    id=uuid.uuid4(),
                    org_id=uuid.uuid4(),
                    name=fake.name(),
                    created_date=datetime.utcnow(),
                    envvars=environment.schemas.EnvironmentVars(__root__=[]),
                    secrets=environment.schemas.EnvironmentSecrets(__root__=[])
                )
            )
        assert await tasks.store_integration_secrets(i) is None


@pytest.mark.anyio
async def test_store_integration_secrets_fails_on_gcp_metadata_not_found(stack_ready, fake: Faker) -> None:
    with mock_gcp_calls(with_error_on_gcp_metadata=True):
        i = schemas.IntegrationFull(
            id=uuid.uuid4(),
            org_id=uuid.uuid4(),
            name=fake.name(),
            provider="slack",
            vendor=None,
            environment=environment.schemas.Environment(
                id=uuid.uuid4(),
                org_id=uuid.uuid4(),
                name=fake.name(),
                created_date=datetime.utcnow(),
                envvars=environment.schemas.EnvironmentVars(__root__=[]),
                secrets=environment.schemas.EnvironmentSecrets(__root__=[{
                    "key": "my-secret",
                    "var_name": "MY_SECRET",
                    "value": "hello"
                }])
            )
        )

        with pytest.raises(errors.IntegrationSecretCreationError):
            await tasks.store_integration_secrets(i)


@pytest.mark.anyio
async def test_store_integration_secrets_fails_on_gcp_secret_creation_failed(stack_ready, fake: Faker) -> None:
    with mock_gcp_calls(with_error_on_secret_version_creation=True):
        i = schemas.IntegrationFull(
            id=uuid.uuid4(),
            org_id=uuid.uuid4(),
            name=fake.name(),
            provider="slack",
            vendor=None,
            environment=environment.schemas.Environment(
                id=uuid.uuid4(),
                org_id=uuid.uuid4(),
                name=fake.name(),
                created_date=datetime.utcnow(),
                envvars=environment.schemas.EnvironmentVars(__root__=[]),
                secrets=environment.schemas.EnvironmentSecrets(__root__=[{
                    "key": "my-secret",
                    "var_name": "MY_SECRET",
                    "value": "hello"
                }])
            )
        )

        with pytest.raises(errors.IntegrationSecretCreationError):
            await tasks.store_integration_secrets(i)


@pytest.mark.anyio
async def test_store_integration_secrets(stack_ready, fake: Faker) -> None:
    with mock_gcp_calls():
        i = schemas.IntegrationFull(
            id=uuid.uuid4(),
            org_id=uuid.uuid4(),
            name=fake.name(),
            provider="slack",
            vendor=None,
            environment=environment.schemas.Environment(
                id=uuid.uuid4(),
                org_id=uuid.uuid4(),
                name=fake.name(),
                created_date=datetime.utcnow(),
                envvars=environment.schemas.EnvironmentVars(__root__=[]),
                secrets=environment.schemas.EnvironmentSecrets(__root__=[{
                    "key": "my-secret",
                    "var_name": "MY_SECRET",
                    "value": "hello"
                }])
            )
        )

        try:
            await tasks.store_integration_secrets(i)
        except:
            pytest.fail("creating integration should not fail")
