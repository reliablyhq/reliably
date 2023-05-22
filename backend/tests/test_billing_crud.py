import secrets
import uuid
from datetime import datetime, timezone

import pytest
from faker import Faker

from reliably_app import organization
from reliably_app.billing import crud, schemas
from reliably_app.database import SessionLocal


@pytest.mark.anyio
async def test_create_checkout_session(stack_ready, fake: Faker):
    org_id = str(uuid.uuid4())
    provider_id = str(uuid.uuid4())

    checkout = schemas.BillingCheckoutSessionCreate(
        org_id=org_id,
        provider_id=provider_id,
        session={}
    )

    async with SessionLocal() as db:
        cs = await crud.create_checkout_session(db, checkout)
        assert cs.id is not None

    async with SessionLocal() as db:
        sessions = await crud.get_checkout_sessions(db, org_id)

    assert len(sessions) == 1
    assert sessions[0].id == cs.id
    assert str(sessions[0].org_id) == org_id


@pytest.mark.anyio
async def test_delete_checkout_session(stack_ready, fake: Faker):
    org_id = str(uuid.uuid4())
    provider_id = str(uuid.uuid4())

    checkout = schemas.BillingCheckoutSessionCreate(
        org_id=org_id,
        provider_id=provider_id,
        session={}
    )

    async with SessionLocal() as db:
        cs = await crud.create_checkout_session(db, checkout)
        assert cs.id is not None

    async with SessionLocal() as db:
        sessions = await crud.get_checkout_sessions(db, org_id)

    assert len(sessions) == 1
    assert sessions[0].id == cs.id
    assert str(sessions[0].org_id) == org_id

    async with SessionLocal() as db:
        await crud.delete_checkout_session(db, org_id, cs.id)

    async with SessionLocal() as db:
        sessions = await crud.get_checkout_sessions(db, org_id)

    assert len(sessions) == 0


@pytest.mark.anyio
async def test_update_checkout_session(stack_ready, fake: Faker):
    org_id = str(uuid.uuid4())
    provider_id = str(uuid.uuid4())

    checkout = schemas.BillingCheckoutSessionCreate(
        org_id=org_id,
        provider_id=provider_id,
        session={}
    )

    async with SessionLocal() as db:
        cs = await crud.create_checkout_session(db, checkout)
        assert cs.id is not None

    async with SessionLocal() as db:
        sessions = await crud.get_checkout_sessions(db, org_id)

    assert len(sessions) == 1
    assert sessions[0].id == cs.id
    assert str(sessions[0].org_id) == org_id

    async with SessionLocal() as db:
        await crud.update_checkout_session(db, org_id, cs.id, {"name": "joe"})

    async with SessionLocal() as db:
        sessions = await crud.get_checkout_sessions(db, org_id)

    assert len(sessions) == 1
    assert sessions[0].id == cs.id
    assert str(sessions[0].org_id) == org_id
    assert sessions[0].session == {"name": "joe"}


@pytest.mark.anyio
async def test_update_session_by_provider_id(stack_ready, fake: Faker):
    org_id = str(uuid.uuid4())
    provider_id = str(uuid.uuid4())

    checkout = schemas.BillingCheckoutSessionCreate(
        org_id=org_id,
        provider_id=provider_id,
        session={}
    )

    async with SessionLocal() as db:
        cs = await crud.create_checkout_session(db, checkout)
        assert cs.id is not None

    async with SessionLocal() as db:
        sessions = await crud.get_checkout_sessions(db, org_id)

    assert len(sessions) == 1
    assert sessions[0].id == cs.id
    assert str(sessions[0].org_id) == org_id

    async with SessionLocal() as db:
        await crud.update_session_by_provider_id(db, provider_id, {"name": "joe"})

    async with SessionLocal() as db:
        sessions = await crud.get_checkout_sessions(db, org_id)

    assert len(sessions) == 1
    assert sessions[0].id == cs.id
    assert str(sessions[0].org_id) == org_id
    assert sessions[0].session == {"name": "joe"}


@pytest.mark.anyio
async def test_create_subscription(stack_ready, fake: Faker):
    org_id = str(uuid.uuid4())
    checkout_session_id = str(uuid.uuid4())

    sub = schemas.BillingSubscriptionCreate(
        org_id=org_id,
        provider_id=secrets.token_hex(),
        checkout_session_id=checkout_session_id,
        status="active"
    )

    async with SessionLocal() as db:
        s = await crud.create_subscription(db, sub)
        assert s.id is not None

    async with SessionLocal() as db:
        assert await crud.count_subscriptions(db, org_id) == 1


@pytest.mark.anyio
async def test_delete_subscription(stack_ready, fake: Faker):
    org_id = str(uuid.uuid4())
    checkout_session_id = str(uuid.uuid4())

    sub = schemas.BillingSubscriptionCreate(
        org_id=org_id,
        provider_id=secrets.token_hex(),
        checkout_session_id=checkout_session_id,
        status="active"
    )

    async with SessionLocal() as db:
        s = await crud.create_subscription(db, sub)
        assert s.id is not None

    async with SessionLocal() as db:
        assert await crud.count_subscriptions(db, org_id) == 1

    async with SessionLocal() as db:
        await crud.delete_subscription(db, org_id, s.id)

    async with SessionLocal() as db:
        assert await crud.count_subscriptions(db, org_id) == 0


@pytest.mark.anyio
async def test_get_current_subscription(stack_ready, fake: Faker):
    org_id = str(uuid.uuid4())
    checkout_session_id = str(uuid.uuid4())

    sub = schemas.BillingSubscriptionCreate(
        org_id=org_id,
        provider_id=secrets.token_hex(),
        checkout_session_id=checkout_session_id,
        status="active"
    )

    async with SessionLocal() as db:
        s = await crud.create_subscription(db, sub)
        assert s.id is not None

    pl = schemas.BillingPlanCreate(
        org_id=org_id,
        active=True,
        subscription_id=s.id,
        definition=schemas.BillingPlanDefinition(
            name="free",
            limits=schemas.BillingFreePlanLimits()
        )
    )

    async with SessionLocal() as db:
        p = await crud.create_plan(db, pl)
        assert p.id is not None

    async with SessionLocal() as db:
        cs = await crud.get_current_subscription(db, org_id)
        assert cs.id == s.id


@pytest.mark.anyio
async def test_create_subscription(stack_ready, fake: Faker):
    org_id = str(uuid.uuid4())
    checkout_session_id = str(uuid.uuid4())

    sub = schemas.BillingSubscriptionCreate(
        org_id=org_id,
        provider_id=secrets.token_hex(),
        checkout_session_id=checkout_session_id,
        status="active"
    )

    async with SessionLocal() as db:
        s = await crud.create_subscription(db, sub)
        assert s.id is not None

    start = datetime.now()
    end = datetime.now()

    async with SessionLocal() as db:
        await crud.update_subscription(
            db, s.id, {
                "status": "incomplete",
                "id": secrets.token_hex(),
                "period_start": start,
                "period_end": end,
            }
        )

    async with SessionLocal() as db:
        sc = await crud.get_subscription(db, org_id, s.id)
        assert sc.status == "incomplete"
        assert sc.period_end == end
        assert sc.period_start == start


@pytest.mark.anyio
async def test_does_subscription_belong_to_org(stack_ready, fake: Faker):
    org_id = str(uuid.uuid4())
    checkout_session_id = str(uuid.uuid4())

    sub = schemas.BillingSubscriptionCreate(
        org_id=org_id,
        provider_id=secrets.token_hex(),
        checkout_session_id=checkout_session_id,
        status="active"
    )

    async with SessionLocal() as db:
        s = await crud.create_subscription(db, sub)
        assert s.id is not None

    async with SessionLocal() as db:
        assert await crud.does_subscription_belong_to_org(db, org_id, s.id) is True
        assert await crud.does_subscription_belong_to_org(db, org_id, str(uuid.uuid4())) is False


@pytest.mark.anyio
async def test_create_invoice(stack_ready, fake: Faker):
    org_id = str(uuid.uuid4())
    subscription_id = str(uuid.uuid4())

    inv = schemas.BillingInvoiceCreate(
        org_id=org_id,
        provider_id=secrets.token_hex(),
        subscription_id=subscription_id,
        status="paid"
    )

    async with SessionLocal() as db:
        i = await crud.create_invoice(db, inv)
        assert i.id is not None

    async with SessionLocal() as db:
        assert await crud.count_invoices(db, org_id) == 1


@pytest.mark.anyio
async def test_delete_invoice(stack_ready, fake: Faker):
    org_id = str(uuid.uuid4())
    subscription_id = str(uuid.uuid4())

    inv = schemas.BillingInvoiceCreate(
        org_id=org_id,
        provider_id=secrets.token_hex(),
        subscription_id=subscription_id,
        status="paid"
    )

    async with SessionLocal() as db:
        i = await crud.create_invoice(db, inv)
        assert i.id is not None

    async with SessionLocal() as db:
        assert await crud.count_invoices(db, org_id) == 1

    async with SessionLocal() as db:
        i = await crud.delete_invoice(db, org_id, i.id)

    async with SessionLocal() as db:
        assert await crud.count_invoices(db, org_id) == 0


@pytest.mark.anyio
async def test_get_invoices(stack_ready, fake: Faker):
    org_id = str(uuid.uuid4())
    subscription_id = str(uuid.uuid4())

    inv = schemas.BillingInvoiceCreate(
        org_id=org_id,
        provider_id=secrets.token_hex(),
        subscription_id=subscription_id,
        status="paid"
    )

    async with SessionLocal() as db:
        i = await crud.create_invoice(db, inv)
        assert i.id is not None

    async with SessionLocal() as db:
        invoices = await crud.get_invoices(db, org_id, subscription_id)

    assert len(invoices) == 1
    assert invoices[0].id == i.id


@pytest.mark.anyio
async def test_create_plan(stack_ready, fake: Faker):
    org_id = str(uuid.uuid4())
    subscription_id = str(uuid.uuid4())

    inv = schemas.BillingPlanCreate(
        org_id=org_id,
        subscription_id=subscription_id,
        active=True,
        definition=schemas.BillingPlanDefinition(
            name="free",
            limits=schemas.BillingFreePlanLimits()
        )
    )

    async with SessionLocal() as db:
        p = await crud.create_plan(db, inv)
        assert p.id is not None

    async with SessionLocal() as db:
        plan = await crud.get_active_plan(db, org_id)

    assert plan.id == p.id


@pytest.mark.anyio
async def test_switch_plan(stack_ready, fake: Faker):
    org_id = str(uuid.uuid4())
    subscription_id = str(uuid.uuid4())

    pl = schemas.BillingPlanCreate(
        org_id=org_id,
        subscription_id=subscription_id,
        active=True,
        definition=schemas.BillingPlanDefinition(
            name="free",
            limits=schemas.BillingFreePlanLimits()
        )
    )

    async with SessionLocal() as db:
        p = await crud.create_plan(db, pl)
        assert p.id is not None

    async with SessionLocal() as db:
        plan = await crud.get_active_plan(db, org_id)
        assert plan.id == p.id
    
    pl2 = schemas.BillingPlanCreate(
        org_id=org_id,
        subscription_id=subscription_id,
        active=True,
        definition=schemas.BillingPlanDefinition(
            name="free",
            limits=schemas.BillingFreePlanLimits()
        )
    )

    async with SessionLocal() as db:
        p2 = await crud.switch_plan(pl2)

    async with SessionLocal() as db:
        plan = await crud.get_active_plan(db, org_id)
        assert plan.id == p2.id

    async with SessionLocal() as db:
        plans = await crud.get_plans(db, org_id)

    assert len(plans) == 2
