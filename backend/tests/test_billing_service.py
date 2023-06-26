import secrets
import uuid
from typing import Dict
from unittest.mock import patch

import pytest
import stripe
from faker import Faker
from fastapi import FastAPI
from httpx import AsyncClient

from reliably_app import billing, organization, token
from reliably_app.billing.webhook import handle_event
from reliably_app.database import SessionLocal
from reliably_app.config import Settings, get_settings


@pytest.mark.anyio
async def test_subscription_requires_stripe_key_to_be_set(
    application: FastAPI,
    client: AsyncClient, authed: None, settings: Settings,
) -> None:
    try:
        KEY = settings.STRIPE_API_KEY
        settings.STRIPE_API_KEY = None
        application.dependency_overrides[get_settings] = lambda: settings

        authed_org, _, authed_token = authed
        headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

        response = await client.post(
            f"/api/v1/organization/{str(authed_org.id)}/subscriptions/checkout",
            headers=headers,
            json={
                "org_name": "lex luthor",
                "plan_name": "start"
            }
        )
        assert response.status_code == 503
    finally:
        settings.STRIPE_API_KEY = KEY
        application.dependency_overrides.pop(get_settings, None)


@pytest.mark.anyio
async def test_subscription_fails_if_org_name_does_not_respect_expectations(
    client: AsyncClient, authed: None,
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/subscriptions/checkout",
        headers=headers,
        json={
            "org_name": "le",  # name too short is rejected
            "plan_name": "start"
        }
    )
    assert response.status_code == 422

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/subscriptions/checkout",
        headers=headers,
        json={
            "org_name": "le" * 33,  # name too long is rejected
            "plan_name": "start"
        }
    )
    assert response.status_code == 422


@pytest.mark.anyio
async def test_subscription_fails_if_org_name_already_taken(
    client: AsyncClient, authed: None, mock_cloud_resources_creation: None,
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    with mock_cloud_resources_creation():
        response = await client.post(
            f"/api/v1/organization/{str(authed_org.id)}/subscriptions/checkout",
            headers=headers,
            json={
                "org_name": authed_org.name,
                "plan_name": "start"
            }
        )
        assert response.status_code == 409, response.json()


@pytest.mark.anyio
async def test_subscription_fails_if_org_id_is_invalid(
    client: AsyncClient, authed: None, mock_cloud_resources_creation: None,
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    with mock_cloud_resources_creation():
        response = await client.post(
            f"/api/v1/organization/{str(authed_org.id)}/subscriptions/checkout",
            headers=headers,
            json={
                "org_id": str(uuid.uuid4()),
                "upgrade": True,
                "plan_name": "start"
            }
        )
        assert response.status_code == 404, response.json()


@pytest.mark.anyio
async def test_subscription_fails_if_user_not_part_of_org(
    client: AsyncClient, authed: None, mock_cloud_resources_creation: None, fake: Faker,
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    name = fake.company()
    with mock_cloud_resources_creation():
        response = await client.post(
            "/api/v1/organization", json={"name": name}, headers=headers
        )
        assert response.status_code == 201
        org = response.json()

    username = fake.name()
    email = fake.company_email()
    response = await client.post(
        "/api/v1/user",
        json={"username": username, "email": email, "openid": {"sub": "xyz"}},
        headers=headers,
    )
    assert response.status_code == 201
    user = response.json()

    async with SessionLocal() as db:
        t = token.schemas.TokenCreate(name="hey")
        new_token = await token.crud.create_token(
            db, org["id"], user["id"], t
        )
        new_token_value = new_token.token.decode("utf-8")

    headers = {"Authorization": f"Bearer {new_token_value}"}
    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/subscriptions/checkout",
        headers=headers,
        json={
            "org_id": str(authed_org.id),
            "upgrade": True,
            "plan_name": "start"
        }
    )
    assert response.status_code == 403


@pytest.mark.anyio
async def test_subscription_fails_if_org_billing_plan_is_not_a_paid_plan(
    client: AsyncClient, authed: None,
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    response = await client.post(
        f"/api/v1/organization/{str(authed_org.id)}/subscriptions/checkout",
        headers=headers,
        json={
            "org_id": str(authed_org.id),
            "upgrade": True,
            "plan_name": "start"
        }
    )
    assert response.status_code == 400, response.json()


@pytest.mark.anyio
async def test_subscription_needs_to_be_an_upgrade(
    client: AsyncClient, authed: None, mock_cloud_resources_creation: None,
) -> None:
    authed_org, _, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    with mock_cloud_resources_creation():
        response = await client.post(
            f"/api/v1/organization/{str(authed_org.id)}/subscriptions/checkout",
            headers=headers,
            json={
                "org_id": str(authed_org.id),
                "upgrade": False,
                "plan_name": "start"
            }
        )
        assert response.status_code == 400


@pytest.mark.anyio
async def test_subscription_creates_a_new_org(
    client: AsyncClient, authed: None, mock_cloud_resources_creation: None, fake: Faker,
) -> None:
    authed_org, authed_user, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    name = fake.company()

    with patch("reliably_app.billing.service.stripe", autospec=True) as c:
        s = stripe.checkout.Session(id=secrets.token_hex())
        s["url"] = "https://stripe/blah"

        c.checkout.Session.create.return_value = s
        with mock_cloud_resources_creation():
            response = await client.post(
                f"/api/v1/organization/{str(authed_org.id)}/subscriptions/checkout",
                headers=headers,
                json={
                    "org_name": name,
                    "plan_name": "start"
                }
            )
            assert response.status_code == 200
            r = response.json()
            assert "link" in r

    async with SessionLocal() as db:
        orgs = await organization.crud.get_user_orgs(db, authed_user.id)

        for org in orgs:
            if org.name == name:
                sessions = await billing.crud.get_checkout_sessions(
                    db, org.id
                )
                assert len(sessions) == 1
                break


@pytest.mark.anyio
async def test_subscription_get_info_after_upgrade_to_start(
    client: AsyncClient, authed: None, mock_cloud_resources_creation: None,
    fake: Faker, session_cookie: Dict[str, str]
) -> None:
    authed_org, authed_user, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    name = fake.company()

    with patch("reliably_app.billing.service.stripe", autospec=True) as c:
        s = stripe.checkout.Session(id=secrets.token_hex())
        s["url"] = "https://stripe/blah"

        c.checkout.Session.create.return_value = s
        with mock_cloud_resources_creation():
            response = await client.post(
                f"/api/v1/organization/{str(authed_org.id)}/subscriptions/checkout",
                headers=headers,
                json={
                    "org_name": name,
                    "plan_name": "start"
                }
            )
            assert response.status_code == 200, response.json()
            r = response.json()
            assert "link" in r

    response = await client.get("/api/me/info", cookies=session_cookie)
    me = response.json()

    new_org = ""
    for o in me["orgs"]:
        if o["name"] == name:
            new_org = o["id"]
            break

    async with SessionLocal() as db:
        plans = await billing.crud.get_plans(db, new_org)
        plan_id = plans[0].id

    sub_id = secrets.token_hex()
    event = {
        "type": "invoice.paid",
        "data": {
            "object": {
                "id": secrets.token_hex(),
                "subscription": sub_id,
                "billing_reason": "subscription_create",
                "status": "paid"
            }
        }
    }

    with patch("reliably_app.billing.webhook.stripe", autospec=True) as c:
        s = stripe.Subscription(id=sub_id)
        s["status"] = "active"
        s["metadata"] = {
            "org_id": new_org,
            "checkout_id": str(uuid.uuid4()),
            "plan_id": plan_id
        }
        c.Subscription.retrieve.return_value = s

        await handle_event(event)


    response = await client.get(
        f"/api/v1/organization/{new_org}/subscriptions/current",
        headers=headers,
    )
    assert response.status_code == 200
    info = response.json()
    assert info["org_id"] == new_org
    assert info["subscription"] is not None
    assert info["plan"]["name"] == "start"
    assert info["plan"]["remaining"]["executions"] == 5
    assert info["plan"]["remaining"]["experiments"] == -1
    assert info["plan"]["remaining"]["minutes"] == 300
    assert info["plan"]["remaining"]["members"] == 2


@pytest.mark.anyio
async def test_subscription_get_info_after_upgrade_to_scale(
    client: AsyncClient, authed: None, mock_cloud_resources_creation: None,
    fake: Faker, session_cookie: Dict[str, str]
) -> None:
    authed_org, authed_user, authed_token = authed
    headers = {"Authorization": f"Bearer {authed_token.token.decode('utf-8')}"}

    name = fake.company()

    with patch("reliably_app.billing.service.stripe", autospec=True) as c:
        s = stripe.checkout.Session(id=secrets.token_hex())
        s["url"] = "https://stripe/blah"

        c.checkout.Session.create.return_value = s
        with mock_cloud_resources_creation():
            response = await client.post(
                f"/api/v1/organization/{str(authed_org.id)}/subscriptions/checkout",
                headers=headers,
                json={
                    "org_name": name,
                    "plan_name": "scale"
                }
            )
            assert response.status_code == 200, response.json()
            r = response.json()
            assert "link" in r

    response = await client.get("/api/me/info", cookies=session_cookie)
    me = response.json()

    new_org = ""
    for o in me["orgs"]:
        if o["name"] == name:
            new_org = o["id"]
            break

    async with SessionLocal() as db:
        plans = await billing.crud.get_plans(db, new_org)
        plan_id = plans[0].id

    sub_id = secrets.token_hex()
    event = {
        "type": "invoice.paid",
        "data": {
            "object": {
                "id": secrets.token_hex(),
                "subscription": sub_id,
                "billing_reason": "subscription_create",
                "status": "paid"
            }
        }
    }

    with patch("reliably_app.billing.webhook.stripe", autospec=True) as c:
        s = stripe.Subscription(id=sub_id)
        s["status"] = "active"
        s["metadata"] = {
            "org_id": new_org,
            "checkout_id": str(uuid.uuid4()),
            "plan_id": plan_id
        }
        c.Subscription.retrieve.return_value = s

        await handle_event(event)


    response = await client.get(
        f"/api/v1/organization/{new_org}/subscriptions/current",
        headers=headers,
    )
    assert response.status_code == 200
    info = response.json()
    assert info["org_id"] == new_org
    assert info["subscription"] is not None
    assert info["plan"]["name"] == "scale"
    assert info["plan"]["remaining"]["executions"] == -1
    assert info["plan"]["remaining"]["experiments"] == -1
    assert info["plan"]["remaining"]["minutes"] == -1
    assert info["plan"]["remaining"]["members"] == 4

    response = await client.get(
        f"/api/v1/organization/{new_org}/subscriptions/",
        headers=headers,
    )
    assert response.status_code == 200
    subs = response.json()
    assert len(subs) == 1

    response = await client.get(
        f"/api/v1/organization/{new_org}/subscriptions/{subs[0]['id']}",
        headers=headers,
    )
    assert response.status_code == 200
