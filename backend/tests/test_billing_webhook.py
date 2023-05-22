import secrets
import uuid
from unittest.mock import patch

import pytest
import stripe
from fastapi import FastAPI
from httpx import AsyncClient

from reliably_app import billing, organization
from reliably_app.billing.webhook import handle_event
from reliably_app.config import Settings, get_settings
from reliably_app.database import SessionLocal


@pytest.mark.anyio
async def test_requires_stripe_signature(client: AsyncClient, authed: None) -> None:
    response = await client.post(
        f"/webhooks/billing/events",
        headers={},
        json={
            "type": "invoice.paid",
            "data": {
                "object": {
                    "id": secrets.token_hex(),
                    "subscription": secrets.token_hex(),
                    "billing_reason": "subscription_create",
                    "status": "paid"
                }
            }
        }
    )
    assert response.status_code == 400


@pytest.mark.anyio
async def test_requires_event(client: AsyncClient, authed: None) -> None:
    response = await client.post(
        f"/webhooks/billing/events",
        headers={
            "stripe-signature": secrets.token_hex(),
        },
    )
    assert response.status_code == 400


@pytest.mark.anyio
async def test_message_must_match_signature(
    application: FastAPI, client: AsyncClient, authed: None, settings: Settings
) -> None:
    try:
        settings.STRIPE_API_KEY = None
        application.dependency_overrides[get_settings] = lambda: settings

        with patch("reliably_app.billing.webhook.stripe", autospec=True) as c:
            c.Webhook.construct_event.side_effect = ValueError("boom")

            response = await client.post(
                f"/webhooks/billing/events",
                headers={
                    "stripe-signature": secrets.token_hex(),
                },
                json={
                    "type": "invoice.paid",
                    "data": {
                        "object": {
                            "id": secrets.token_hex(),
                            "subscription": secrets.token_hex(),
                            "billing_reason": "subscription_create",
                            "status": "paid"
                        }
                    }
                }
            )
            assert response.status_code == 400
    finally:
        application.dependency_overrides.pop(get_settings, None)


@pytest.mark.anyio
async def test_invoice_paid(authed: None) -> None:
    authed_org, authed_user, authed_token = authed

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
            "org_id": str(authed_org.id),
            "checkout_id": str(uuid.uuid4()),
            "plan_id": str(uuid.uuid4()),
            
        }
        c.Subscription.retrieve.return_value = s

        await handle_event(event)

        async with SessionLocal() as db:
            subs = await billing.crud.get_subscriptions(db, authed_org.id)
            assert len(subs) == 1

            for sub in subs:
                invoices = await billing.crud.get_invoices(db, authed_org.id, sub.id)
                assert len(invoices) == 1


@pytest.mark.anyio
async def test_invoice_cycle(authed: None) -> None:
    authed_org, authed_user, authed_token = authed

    sub_id = secrets.token_hex()
    event = {
        "type": "invoice.paid",
        "data": {
            "object": {
                "id": secrets.token_hex(),
                "subscription": sub_id,
                "billing_reason": "subscription_cycle",
                "status": "paid"
            }
        }
    }

    with patch("reliably_app.billing.webhook.stripe", autospec=True) as c:
        s = stripe.Subscription(id=sub_id)
        s["status"] = "active"
        s["metadata"] = {
            "org_id": str(authed_org.id),
            "checkout_id": str(uuid.uuid4()),
            "plan_id": str(uuid.uuid4()),
            
        }
        c.Subscription.retrieve.return_value = s

        await handle_event(event)

        async with SessionLocal() as db:
            subs = await billing.crud.get_subscriptions(db, authed_org.id)
            assert len(subs) == 1

            org = await organization.crud.get_org(db, authed_org.id)
            assert org.consumed_minutes == 0

            for sub in subs:
                invoices = await billing.crud.get_invoices(db, authed_org.id, sub.id)
                assert len(invoices) == 1



@pytest.mark.anyio
async def test_checkout_session_completed(authed: None) -> None:
    async with SessionLocal() as db:
        org = await organization.crud.create_org(
            db, organization.schemas.OrganizationCreate(name="hey"),
            pending=True
        )

    async with SessionLocal() as db:
        checkout = await billing.crud.create_checkout_session(
            db,
            billing.schemas.BillingCheckoutSessionCreate(org_id=org.id),
        )

    event = {
        "type": "checkout.session.completed",
        "data": {
            "object": {
                "status": "complete",
                "metadata": {
                    "org_id": str(org.id),
                    "checkout_id": str(checkout.id),
                }
            }
        }
    }


    await handle_event(event)

    async with SessionLocal() as db:
        checkouts = await billing.crud.get_checkout_sessions(db, org.id)
        assert checkouts[0].id == checkout.id
        assert checkouts[0].session["status"] == "complete"

        db_org = await organization.crud.get_org(db, org.id)
        assert db_org.pending is False
        assert db_org.blocked is False


@pytest.mark.anyio
async def test_checkout_session_expired(authed: None) -> None:
    async with SessionLocal() as db:
        org = await organization.crud.create_org(
            db, organization.schemas.OrganizationCreate(name="hey"),
            pending=True
        )

    async with SessionLocal() as db:
        checkout = await billing.crud.create_checkout_session(
            db,
            billing.schemas.BillingCheckoutSessionCreate(org_id=org.id),
        )

    event = {
        "type": "checkout.session.expired",
        "data": {
            "object": {
                "status": "expired",
                "metadata": {
                    "org_id": str(org.id),
                    "checkout_id": str(checkout.id),
                }
            }
        }
    }

    await handle_event(event)

    async with SessionLocal() as db:
        checkouts = await billing.crud.get_checkout_sessions(db, org.id)
        assert checkouts[0].id == checkout.id
        assert checkouts[0].session["status"] == "expired"

        db_org = await organization.crud.get_org(db, org.id)
        assert db_org.pending is True
        assert db_org.blocked is True