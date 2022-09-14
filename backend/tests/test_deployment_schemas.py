import secrets
from uuid import uuid4

import pytest
from faker import Faker

from app.deployment import schemas


def test_deployment(fake: Faker):
    name = fake.name()
    now = fake.date_time()
    dep_id = uuid4()
    org_id = uuid4()
    repo = "https://github.com/my/repo"
    gh_dep_name = fake.name()
    token = secrets.token_hex(16)

    u = schemas.Deployment(
        id=dep_id,
        org_id=org_id,
        name=name,
        created_date=now,
        definition=schemas.DeploymentGitHubDefinition(
            repo=repo, name=gh_dep_name, token=token
        ),
    )
    assert u.id == dep_id
    assert u.org_id == org_id
    assert u.name == name
    assert u.created_date == now
    assert u.definition.type == "github"
    assert u.definition.repo == repo
    assert u.definition.name == gh_dep_name
    assert u.definition.token.get_secret_value() == token


def test_deployment_requires_github_url(fake: Faker):
    name = fake.name()
    now = fake.date_time()
    dep_id = uuid4()
    org_id = uuid4()
    repo = "https://whatever.com/my/repo"
    gh_dep_name = fake.name()
    token = secrets.token_hex(16)

    with pytest.raises(ValueError):
        schemas.Deployment(
            id=dep_id,
            org_id=org_id,
            name=name,
            created_date=now,
            definition=schemas.DeploymentGitHubDefinition(
                repo=repo, name=gh_dep_name, token=token
            ),
        )
