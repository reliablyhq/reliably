from base64 import b64decode
from unittest.mock import AsyncMock
from urllib.parse import parse_qs, urlparse

import pytest
from async_asgi_testclient import TestClient
from faker import Faker

from app.login import oauth, service
from app.login.providers.github import GitHub


@pytest.mark.anyio
async def test_with_invalid_provider_should_fail(
    client: TestClient, fake: Faker
) -> None:
    response = await client.get("/login/with/plain")
    assert response.status_code == 404


@pytest.mark.anyio
async def test_with_unimplemented_provider_should_fail(
    client: TestClient, fake: Faker
) -> None:
    try:
        service.OAUTH_PROVIDERS = {"github": GitHub, "gitlab": None}
        response = await client.get("/login/with/gitlab")
        assert response.status_code == 404
    finally:
        service.OAUTH_PROVIDERS = {"github": GitHub}


@pytest.mark.anyio
async def test_should_redirect_to_github(
    client: TestClient, fake: Faker
) -> None:
    response = await client.get("/login/with/github", allow_redirects=False)
    assert response.status_code == 302
    assert response.headers["content-length"] == "0"

    loc = urlparse(response.headers["location"])
    assert loc.scheme == "https"
    assert loc.netloc == "github.com"
    assert loc.path == "/login/oauth/authorize"

    qs = parse_qs(loc.query, keep_blank_values=True)
    assert qs["response_type"] == ["code"]
    assert "client_id" in qs
    assert qs["client_id"] != [""]
    assert qs["redirect_uri"] == [
        "http://localhost/login/with/github/authorized"
    ]
    assert b64decode(qs["state"][0]) == b"{}"


@pytest.mark.anyio
async def test_auth_with_github_without_a_code_or_idtoken_will_fail(
    client: TestClient, fake: Faker
) -> None:
    response = await client.get(
        "/login/with/github/authorized",
        query_string={"code": ""},
        allow_redirects=False,
    )
    assert response.status_code == 401


@pytest.mark.anyio
async def test_login_with_github(
    stack_ready, client: TestClient, fake: Faker
) -> None:
    gh = oauth.github
    try:
        m = AsyncMock()
        m.authorize_access_token.return_value = {}
        m.userinfo.return_value = {
            "id": "80",
            "name": fake.name(),
            "email": fake.company_email(),
            "login": fake.user_name(),
            "html_url": fake.url(),
            "avatar_url": fake.url(),
            "blog": fake.url(),
        }
        oauth.github = m
        response = await client.get(
            "/login/with/github/authorized",
            query_string={"code": "xyz"},
            allow_redirects=False,
        )
        assert response.status_code == 302
        assert "session" in response.cookies
        assert "context" in response.headers["location"]
        loc = response.headers["location"]
        qs = parse_qs(urlparse(loc).query)
        org_id = qs["context"][0]
        response = await client.get(
            f"/api/organization/{org_id}/", cookies=response.cookies
        )
        assert response.status_code == 200, response.json()

        response = await client.get(
            "/login/with/github/authorized",
            query_string={"code": "xyz"},
            allow_redirects=False,
        )
        assert response.status_code == 302
        assert "session" in response.cookies
        assert "context" in response.headers["location"]
        loc = response.headers["location"]
        qs = parse_qs(urlparse(loc).query)
        org_id = qs["context"][0]
        response = await client.get(
            f"/api/organization/{org_id}/", cookies=response.cookies
        )
        assert response.status_code == 200
    finally:
        oauth.github = gh


@pytest.mark.anyio
async def test_register_with_github_creates_org_and_user(
    stack_ready, client: TestClient, fake: Faker
) -> None:
    gh = oauth.github
    try:
        m = AsyncMock()
        m.authorize_access_token.return_value = {}
        m.userinfo.return_value = {
            "id": "80",
            "name": fake.name(),
            "email": fake.company_email(),
            "login": fake.user_name(),
            "html_url": fake.url(),
            "avatar_url": fake.url(),
            "blog": fake.url(),
        }
        oauth.github = m
        response = await client.get(
            "/login/with/github/authorized",
            query_string={"code": "xyz"},
            allow_redirects=False,
        )
        assert response.status_code == 302
        assert "session" in response.cookies
        assert "context" in response.headers["location"]
        loc = response.headers["location"]
        qs = parse_qs(urlparse(loc).query)
        org_id = qs["context"][0]
        response = await client.get(
            f"/api/organization/{org_id}/", cookies=response.cookies
        )
        assert response.status_code == 200, response.json()
    finally:
        oauth.github = gh
